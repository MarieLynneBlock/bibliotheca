#!/bin/sh
# Lets an agent do one task on one book without supervision. macOS only.
#
#   LOOSE_TOKEN=<token for that one repository> ./loose.sh <book> <task folder> <command> [arguments]
#
# The task folder holds:
#   task.md   line 1 `title: type(scope): description`, the title of the pull request
#             line 2 `branch: type/short-topic`
#             then the task, in words
#   done/     the files that say when the task is done, such as a test. They are copied
#             over the book, and the book's own check must fail with them at the start.
#
# The agent is the only step that is free. Code decides every other one, in this order:
#   1. a fresh clone of the book from GitHub, on the branch, with the files from done/
#   2. the book's own check, the `Check:` line of its AGENTS.md or, without one, of
#      its .github/copilot-instructions.md. It must fail
#   3. the command, inside the fence and within LOOSE_MINUTES (30 if not set)
#   4. a second clone that takes only what the command committed
#   5. no file touched that needs the owner's review, and no AI tool as contributor
#   6. the book's own check again. It must pass
#   7. Catena's check, with the other books as they are on GitHub
#   8. the push and the pull request. Nothing is merged
#
# The fence: an empty home folder, no variables from this shell except the ones named
# in LOOSE_PASS, no reading of this workspace, ~/.bibliotheca, ~/.familiaris or the keys
# in the real home folder, and no writing outside the folder of the run and the
# temporary folders. The command never sees the token. The command reads the task from
# the file that LOOSE_TASK names.
#
# The fence does not close the network, and it does not limit what the command spends:
# pass the command its own cap, and give it a key with a limit. LOOSE_PUSH=no stops
# after step 7. What reaches `main` is decided on GitHub, not here.
#
# Exit codes: 0 when the pull request is open, 1 when the work was done and did not
# pass, 2 when the run was refused or could not be done.
set -eu

owner=MarieLynneBlock
# The tests set this to a folder with repositories of their own.
github=${LOOSE_GITHUB:-https://github.com}
tools='claude|copilot|anthropic'
types='feature|fix|docs|refactor|perf|test|style|build|ci|chore|revert'

say() { echo "loose: $*" >&2; }
refuse() { say "$1"; exit 2; }
found() { say "$1"; exit 1; }

[ $# -ge 3 ] || refuse "usage: LOOSE_TOKEN=... ./loose.sh <book> <task folder> <command> [arguments]"
book=$1; task=$2; shift 2
case $book in *[!a-z0-9-]* | -* | "") refuse "not the name of a book: $book" ;; esac
[ "$(uname)" = Darwin ] || refuse "the fence is built with sandbox-exec, which only macOS has"
for tool in sandbox-exec git gh uv perl; do
    command -v "$tool" >/dev/null || refuse "$tool is missing"
done
# Without a token of its own the pull request would be opened with the owner's login.
[ -n "${LOOSE_TOKEN:-}" ] || refuse "set LOOSE_TOKEN to a token that can reach only $owner/$book"
minutes=${LOOSE_MINUTES:-30}
case $minutes in *[!0-9]* | "" | 0) refuse "LOOSE_MINUTES must be a number of minutes" ;; esac

[ -f "$task/task.md" ] || refuse "no task.md in $task"
[ -n "$(find "$task/done" -type f 2>/dev/null | head -1)" ] ||
    refuse "no files in $task/done: nothing would say when the task is done"
title=$(sed -n '1s/^title: //p' "$task/task.md")
branch=$(sed -n '2s/^branch: //p' "$task/task.md")
echo "$title" | grep -Eq "^($types)\([a-z0-9-]+\)!?: [a-z].*[^.]$" ||
    refuse "line 1 of task.md must be 'title: type(scope): description'"
echo "$branch" | grep -Eq "^($types|hotfix|release)/[a-z0-9]+([.-][a-z0-9]+)*$" ||
    refuse "line 2 of task.md must be 'branch: type/short-topic'"
[ ${#title} -lt 100 ] || refuse "the title must stay under 100 characters"
scope=$(echo "$title" | sed -E 's/^[a-z]+\(([a-z0-9-]+)\).*/\1/')

real_home=$(cd "$HOME" && pwd -P)
workspace=$(cd "$(dirname "$0")" && pwd -P)
task=$(cd "$task" && pwd -P)
grep -q "https://github.com/$owner/$book)" "$workspace/README.md" ||
    refuse "$book is not a book that the README links"
runs=${LOOSE_HOME:-$real_home/.bibliotheca/loose}
mkdir -p "$runs"
runs=$(cd "$runs" && pwd -P)
run=$runs/$book-$(date -u +%Y%m%dT%H%M%SZ)-$$
mkdir "$run" "$run/home" "$run/check"
cp "$task/task.md" "$run/task.md"
name=$(git config user.name) && email=$(git config user.email) ||
    refuse "git has no user.name and user.email to commit with"

# git and uv look at every folder above the one they work in. They may see that those are
# there, and nothing in them: ~/.bibliotheca is above the run, and stays closed.
above=""
folder=$run
while [ "$folder" != / ]; do
    folder=$(dirname "$folder")
    above="$above (literal \"$folder\")"
done

cat >"$run/fence.sb" <<EOF
(version 1)
(allow default)
(deny file-read* file-write*
    (subpath "$workspace")
    (subpath "$task")
    (subpath "$real_home/.bibliotheca")
    (subpath "$real_home/.familiaris")
    (subpath "$real_home/.ssh")
    (subpath "$real_home/.gnupg")
    (subpath "$real_home/.aws")
    (subpath "$real_home/.config/gh")
    (subpath "$real_home/.claude")
    (subpath "$real_home/.netrc")
    (subpath "$real_home/.git-credentials")
    (subpath "$real_home/Library/Keychains"))
(deny file-write* (subpath "$real_home"))
(allow file-read-metadata$above)
(allow file-read* file-write* (subpath "$run"))
EOF

# Runs a command inside the fence. Variables for it come first, as NAME=value.
fenced() {
    sandbox-exec -f "$run/fence.sb" env -i HOME="$run/home" PATH="$PATH" \
        TERM="${TERM:-dumb}" LANG="${LANG:-C.UTF-8}" GIT_TERMINAL_PROMPT=0 "$@"
}

# --- 1. A fresh clone, on the branch, with the files that say when the task is done.
say "1. clone $owner/$book into $run/book"
git clone --quiet "$github/$owner/$book.git" "$run/book" || refuse "could not clone $owner/$book"
cd "$run/book"
git switch --quiet -c "$branch"
git config user.name "$name"
git config user.email "$email"
base=$(git rev-parse HEAD)
# The book's rules are in AGENTS.md, or for a book without one in the file for Copilot.
check=""
for rules in AGENTS.md .github/copilot-instructions.md; do
    check=$(git show "$base:$rules" 2>/dev/null | sed -n 's/^- Check: `\([^`]*\)`.*/\1/p' | head -1)
    [ -z "$check" ] || break
done
[ -n "$check" ] || refuse "$book has no 'Check:' line in its rules: nothing can say that the job was done"
(cd "$task/done" && find . -type f | sed 's|^\./||' | sort) >"$run/done.txt"
cp -R "$task/done/." .
while read -r file; do git add -f -- "$file"; done <"$run/done.txt"
git diff --cached --quiet && refuse "the files in done/ are in the book already, unchanged"
git commit --quiet -m "test($scope): add the check that says when the task is done"
start=$(git rev-parse HEAD)

# --- 2. The check must be able to fail, and not because the fence stops the tools.
say "2. the check must fail before the work: $check"
{
    fenced git clone --quiet --no-hardlinks "$run/book" "$run/home/try-git" &&
        fenced uv venv --quiet "$run/home/try-uv"
} >"$run/tools.txt" 2>&1 || refuse "git or uv cannot work inside the fence. See $run/tools.txt"
if fenced sh -c "$check" >"$run/check-before.txt" 2>&1; then
    refuse "the check passes before any work was done, so it cannot say when the task is done"
fi

# --- 3. The command, inside the fence and within the time.
say "3. the command, for $minutes minutes at most"
set -- perl -e '
    $seconds = 60 * shift;
    $child = fork;
    if (!$child) { setpgrp(0, 0); exec @ARGV; exit 127 }
    $SIG{ALRM} = sub { kill "TERM", -$child; sleep 5; kill "KILL", -$child; waitpid $child, 0; exit 124 };
    alarm $seconds;
    waitpid $child, 0;
    exit($? & 127 ? 1 : $? >> 8)' "$minutes" "$@"
# The variables named in LOOSE_PASS go in front of it.
count=$#
for var in ${LOOSE_PASS:-}; do
    eval "value=\${$var:-}"
    set -- "$@" "$var=$value"
done
while [ "$count" -gt 0 ]; do
    set -- "$@" "$1"
    shift
    count=$((count - 1))
done
{
    fenced LOOSE_TASK="$run/task.md" "$@" && code=0 || code=$?
    echo "$code" >"$run/command-code.txt"
} 2>&1 | tee "$run/command.txt" >&2
code=$(cat "$run/command-code.txt")
[ "$code" != 124 ] || found "the command was stopped after $minutes minutes"
[ "$code" = 0 ] || say "the command ended with code $code. The checks decide"

# --- 4. A second clone takes only what was committed: no settings, hooks or loose files.
say "4. take what was committed on $branch"
cd "$run/check"
fenced git -C "$run/book" show-ref --quiet --verify "refs/heads/$branch" || found "the branch $branch is gone"
fenced git clone --quiet --no-hardlinks --branch "$branch" "$run/book" "$run/check/$book" 2>"$run/clone.txt" ||
    refuse "could not clone the work in $run/book. See $run/clone.txt"
cd "$run/check/$book"
git merge-base --is-ancestor "$start" HEAD 2>/dev/null ||
    found "the commit with the files from done/ is no longer below the work"
[ "$(git rev-list --count "$start..HEAD")" -gt 0 ] || found "nothing was committed"

# --- 5. Nothing touched that needs the owner's review, and no AI tool as contributor.
say "5. the guarded files and the contributors"
git show "$base:.github/CODEOWNERS" 2>/dev/null | sed -e '/^#/d' -e '/^$/d' -e 's/[[:space:]].*//' >"$run/guarded.txt" || true
git diff --name-only "$start" HEAD >"$run/changed.txt"
bad=0
while read -r file; do
    if grep -Fxq -- "$file" "$run/done.txt"; then
        say "changed a file from done/: $file"; bad=1; continue
    fi
    while read -r pattern; do
        case $pattern in
            */) case "/$file" in "$pattern"*) say "changed a guarded file: $file"; bad=1 ;; esac ;;
            *) [ "/$file" != "$pattern" ] || { say "changed a guarded file: $file"; bad=1; } ;;
        esac
    done <"$run/guarded.txt"
done <"$run/changed.txt"
for commit in $(git rev-list "$base..HEAD"); do
    if git show -s --format='%an <%ae>%n%cn <%ce>' "$commit" | grep -Eiq "$tools" ||
        git show -s --format=%B "$commit" | grep -Eiq "^[^a-z]*((co-authored|signed-off|assisted|generated)-by:|(co-authored|generated) (by|with)).*($tools)"; then
        say "AI attribution in $(git show -s --format='%h %s' "$commit")"; bad=1
    fi
done
[ "$bad" = 0 ] || found "the work touched what it may not touch"

# --- 6. The book's own check must pass now.
say "6. the check must pass after the work: $check"
fenced sh -c "$check" >"$run/check-after.txt" 2>&1 ||
    found "the check still fails. See $run/check-after.txt"

# --- 7. Catena's check, with the other books as they are on GitHub.
say "7. Catena's check"
for url in $(grep -o "https://github.com/$owner/[A-Za-z0-9._-]*" "$workspace/README.md" | sort -u); do
    other=$(basename "$url")
    [ -e "$run/check/$other" ] && continue
    git clone --quiet --depth 1 "$github/$owner/$other.git" "$run/check/$other" 2>/dev/null ||
        refuse "could not clone $other"
done
cd "$run/check/catena-aurea"
code=0
fenced uv run catena.py check --books .. >"$run/catena.txt" 2>&1 || code=$?
[ "$code" != 1 ] || found "the books no longer fit together. See $run/catena.txt"
[ "$code" = 0 ] || refuse "Catena could not run its check. See $run/catena.txt"

# --- 8. The push and the pull request. Nothing is merged here.
cd "$run/check/$book"
if [ "${LOOSE_PUSH:-yes}" = no ]; then
    say "8. not pushed, as asked. The work is on $branch in $run/check/$book"
    exit 0
fi
say "8. push $branch and open the pull request"
git remote set-url origin "$github/$owner/$book.git"
# The push uses the token, never the keychain of the owner.
git config credential.helper '!f() { echo username=x-access-token; echo "password=$GH_TOKEN"; }; f'
GH_TOKEN="$LOOSE_TOKEN" GIT_TERMINAL_PROMPT=0 git push --quiet -u origin "$branch" ||
    refuse "could not push $branch. The work is in $run/check/$book"
{
    echo "## Summary"
    echo
    git log --reverse --format='- %s' "$start..HEAD"
    echo
    echo "## Validation"
    echo
    echo "- \`$check\` failed with the files from \`done/\` before the work, and passes after it."
    echo "- Catena's check passes, with the other books as they are on GitHub."
    echo "- The work changed no file from \`done/\` and none that needs the owner's review."
    echo "- Not checked: the work itself. It was done unattended, inside the fence of \`loose.sh\`, and nobody has read it yet."
} >"$run/pull-request.md"
GH_TOKEN="$LOOSE_TOKEN" gh pr create --repo "$owner/$book" --base main --head "$branch" \
    --title "$title" --body-file "$run/pull-request.md" ||
    refuse "the branch is pushed, but the pull request could not be opened"
