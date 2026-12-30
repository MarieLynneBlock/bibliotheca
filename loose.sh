#!/bin/sh
# Runs an agent, or any command, on one book inside a fence. macOS only.
#
#   LOOSE_TOKEN=<token for that one repository> ./loose.sh <book> <command> [arguments]
#
# The command gets a fresh clone of the book from GitHub, on a new branch, and an empty
# home folder. It cannot read this workspace, ~/.bibliotheca, ~/.familiaris or the keys
# in the real home folder, and it cannot write outside its own folder and the temporary
# folders. It gets no variables from this shell except the ones named in LOOSE_PASS,
# such as LOOSE_PASS="ANTHROPIC_API_KEY".
#
# The fence does not close the network, and it does not judge what the command does.
# What reaches `main` is decided on GitHub: by the ruleset, the checks and the owner.
#
# Exit codes: 2 when the fence could not be built, otherwise the code of the command.
set -eu

owner=MarieLynneBlock
refuse() { echo "loose: $1" >&2; exit 2; }

[ $# -ge 2 ] || refuse "usage: LOOSE_TOKEN=... ./loose.sh <book> <command> [arguments]"
book=$1; shift
case $book in *[!a-z0-9-]* | -* | "") refuse "not the name of a book: $book" ;; esac
[ "$(uname)" = Darwin ] || refuse "the fence is built with sandbox-exec, which only macOS has"
command -v sandbox-exec >/dev/null || refuse "sandbox-exec is missing"
# Without a token of its own the command would work with the owner's login.
[ -n "${LOOSE_TOKEN:-}" ] || refuse "set LOOSE_TOKEN to a token that can reach only $owner/$book"

real_home=$(cd "$HOME" && pwd -P)
workspace=$(cd "$(dirname "$0")" && pwd -P)
runs=${LOOSE_HOME:-$real_home/.bibliotheca/loose}
mkdir -p "$runs"
runs=$(cd "$runs" && pwd -P)
run=$runs/$book-$(date -u +%Y%m%dT%H%M%SZ)-$$
mkdir "$run" "$run/home"

git clone --quiet "https://github.com/$owner/$book.git" "$run/book" || refuse "could not clone $owner/$book"
git -C "$run/book" switch --quiet -c "loose/$(basename "$run")"
git -C "$run/book" config user.name "$(git config user.name)"
git -C "$run/book" config user.email "$(git config user.email)"
# Pushes from the clone use the token, never the keychain of the owner.
git -C "$run/book" config credential.helper \
    '!f() { echo username=x-access-token; echo "password=$GH_TOKEN"; }; f'

cat >"$run/fence.sb" <<EOF
(version 1)
(allow default)
(deny file-read* file-write*
    (subpath "$workspace")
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
(allow file-read* file-write* (subpath "$run"))
EOF

# The variables named in LOOSE_PASS go in front of the command, after the empty start.
count=$#
for name in ${LOOSE_PASS:-}; do
    eval "value=\${$name:-}"
    set -- "$@" "$name=$value"
done
while [ "$count" -gt 0 ]; do
    set -- "$@" "$1"
    shift
    count=$((count - 1))
done
set -- env -i HOME="$run/home" PATH="$PATH" TERM="${TERM:-dumb}" LANG="${LANG:-C.UTF-8}" \
    GH_TOKEN="$LOOSE_TOKEN" GIT_TERMINAL_PROMPT=0 "$@"

echo "loose: $book in $run/book" >&2
cd "$run/book"
exec sandbox-exec -f "$run/fence.sb" "$@"
