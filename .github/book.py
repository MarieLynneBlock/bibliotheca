#!/usr/bin/env python3
"""Set up a book the way its siblings are set up, and check that nothing was forgotten.

    python3 .github/book.py start <book> <code file>    the files that every book has
    python3 .github/book.py check [<book>...]           what is missing or differs, here
    python3 .github/book.py check --github [<book>...]  the same, and the settings on GitHub
    python3 .github/book.py lock <book> [--write]       lock `main` of a book on GitHub

`start` keeps no templates of what the books share: it copies that from the root and from
one book, so there is no extra copy that can fall behind. `check` changes nothing. `lock`
shows what it would do, and does it only with `--write`.

Read it from top to bottom: the index, starting, checking, GitHub, the command line.
Exit codes: 0 when done, 1 when `check` found something, 2 when refused or not possible.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OWNER = "MarieLynneBlock"
MODEL = "clavis-sigillata"  # the book that `start` copies the shared parts from
MODEL_FILE = "clavis.py"
AT_WORK = ["On the shelf", "Open"]
RULES = ["branches", "commits", "pull-requests"]
OWN = "<!-- own:"  # below this line, a file belongs to its book
TODO = re.compile(r"(?<!`)\[TODO\]")  # with a backtick before it, a rule talks about it


class Refused(Exception):
    """It cannot be done, or it must not be."""


def run(*command, folder=None, input=None):
    try:
        done = subprocess.run(command, cwd=folder, input=input, capture_output=True, text=True)
    except OSError as error:
        raise Refused(f"{command[0]} could not run: {error}")
    if done.returncode:
        raise Refused(f"{' '.join(command[:4])}: {done.stderr.strip() or done.stdout.strip()}")
    return done.stdout


def read(path):
    return path.read_text(encoding="utf-8") if path.is_file() else ""


# --- The index --------------------------------------------------------------


def index(root):
    """Return {book: (heading, cells)} for every row that names a book."""
    rows, heading = {}, ""
    for line in read(root / "INDEX.md").splitlines():
        if line.startswith("## "):
            heading = line[3:].strip()
        elif line.startswith("| `") and heading in [*AT_WORK, "Forbidden, in reading order", "Dreams"]:
            cells = [cell.strip() for cell in line.strip().strip("|").split(" | ")]
            rows[cells[0].strip("` ")] = (heading, cells)
    return rows


def books_at_work(root):
    """Every book that is worked on and has files here."""
    return sorted(book for book, (heading, _) in index(root).items()
                  if heading in AT_WORK and files_in(root / book))


def files_in(folder):
    return [path for path in folder.iterdir() if path.name != ".DS_Store"] if folder.is_dir() else []


# --- Starting ---------------------------------------------------------------


def start(root, book, code):
    heading, cells = index(root).get(book, (None, None))
    if heading is None:
        raise Refused(f"{book} is not in INDEX.md: a new idea gets a line there first")
    if heading != "Open":
        raise Refused(f"{book} is under '{heading}': move its row to Open first, if the user agreed")
    if not re.fullmatch(r"[a-z][a-z0-9_]*\.py", code):
        raise Refused(f"not a plain name for a code file: {code}")
    if files_in(root / book):
        raise Refused(f"{book} is not empty: `start` never writes over anything")

    def model(path):
        # From `main`, because the folder itself may be on a branch with half a change.
        return run("git", "show", f"main:{path}", folder=root / MODEL)

    _, means, holds, tagline = cells[:4]
    title = book.replace("-", " ").title()
    check = checks_line(model("AGENTS.md"))
    tail = model("AGENTS.md").partition("## Before you")
    ignored = model(".gitignore").partition("# Secrets")
    if not (check and tail[1] and ignored[1]):
        raise Refused(f"{MODEL} no longer has the parts that `start` copies")

    files = {
        "AGENTS.md": f"""# {title}

Read [README.md](README.md) first, then [{code}]({code}). The code is one file:
[TODO] its parts, in the order in which they are read.

## Always

- [TODO] The rules that only this book has: what it may never do, what it never claims, and
  which change needs a test that tries to get past it.
- Do not open or quote `~/.bibliotheca` unless asked, and never copy anything from it into
  this repository.
- A test never uses the real home folders, a key or the network.
- Do not invent results. Never present an example made by hand as a real run.
- Keep it one code file that can be read in one sitting, and no dependency without asking.
- Out of scope unless asked: [TODO].
- Nothing may depend on one tool: no hooks, slash commands or settings that only
  Claude Code or only Copilot understands.
- Use British spelling in prose. Plain names in the code: the Latin belongs in the README.
- This book has its own git repository and GitHub remote. Commit and push from this
  folder only, and never add it to the parent `bibliotheca` repository.
- Do not run `git init`, commit or push unless asked.
- Check: `{check}`

{tail[1]}{tail[2].replace(MODEL_FILE, code)}""",
        ".github/copilot-instructions.md": f"""# {title}

The full instructions are in [AGENTS.md](../AGENTS.md). Read that file before
you start, unless it is already in your context. It lists which file in
[instructions/](instructions/) to read for each task.

The critical rules, for tools that cannot open it:

- This book has its own git repository and GitHub remote. Commit and push from this
  folder only, and never add it to the parent `bibliotheca` repository.
- [TODO] The few rules of this book that must hold even when AGENTS.md is not read.
- Do not open `~/.bibliotheca` unless asked.
- Do not run `git init`, commit or push unless asked. No AI attribution in commits
  or pull requests.
- Check: `{check}`
""",
        "README.md": f"""# {title}

*{title}*, "{means[:1].lower()}{means[1:]}". {tagline}

[TODO] What it does. The index says: {holds}.

## Run it

You need [uv](https://docs.astral.sh/uv/). [TODO] The first command, its cost, and the exit codes.

The tests:

```sh
{check}
```

## Limits

[TODO] What it does not do, and what a result does not say.
""",
        "pyproject.toml": f"""[project]
name = "{book}"
version = "0.1.0"
description = "[TODO]"
readme = "README.md"
requires-python = ">=3.12"
dependencies = []

[tool.uv]
package = false
""",
        ".gitignore": f"# [TODO] What this book produces, if anything can land here\n\n{ignored[1]}{ignored[2]}",
        ".github/CODEOWNERS": model(".github/CODEOWNERS"),
        ".github/workflows/checks.yml": model(".github/workflows/checks.yml"),
    }
    for name in RULES:
        path = f".github/instructions/{name}.instructions.md"
        shared, marker, own = read(root / path).partition(OWN)
        if not marker:
            raise Refused(f"{path} has no line that starts with '{OWN}'")
        first = own.partition("\n")[0]
        files[path] = f"{shared}{marker}{first}\n\n## In this book\n\n[TODO] {OWN_PART[name]}\n"

    # Everything was read, so nothing is left half done when a part is missing.
    for path, text in files.items():
        file = root / book / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
    (root / book / ".claude").mkdir()
    (root / book / ".claude" / "CLAUDE.md").symlink_to("../AGENTS.md")
    return sorted([*files, ".claude/CLAUDE.md"])


OWN_PART = {
    "branches": "Three examples of a branch for this book.",
    "commits": "The scopes of this book, and three examples of a commit.",
    "pull-requests": "An example of a title, and what a summary here must always say.",
}


def checks_line(text):
    """The command in the `- Check:` line, which loose.sh reads too."""
    match = re.search(r"^- Check: `([^`]+)`", text, re.MULTILINE)
    return match[1] if match else None


# --- Checking ---------------------------------------------------------------


def check_here(root, book):
    """Yield (what should hold, whether it does, what to do about it)."""
    folder = root / book
    heading = index(root).get(book, (None,))[0]
    yield "the index lists it as on the shelf or open", heading in AT_WORK, f"it is under {heading}"
    yield ("the root README links it", f"](https://github.com/{OWNER}/{book})" in read(root / "README.md"),
           "sync.sh clones only what is linked there")

    top = remote = ""
    try:
        top = run("git", "rev-parse", "--show-toplevel", folder=folder).strip()
        remote = run("git", "remote", "get-url", "origin", folder=folder).strip()
    except Refused:
        pass
    own = bool(top) and Path(top).resolve() == folder.resolve()
    yield "it has its own git repository", own, "git here acts on the root"
    if own:
        yield ("its remote has the same name as the folder",
               re.search(rf"[:/]{OWNER}/{re.escape(book)}(\.git)?$", remote) is not None,
               remote or "there is no origin")

    agents, copilot = read(folder / "AGENTS.md"), read(folder / ".github" / "copilot-instructions.md")
    link = folder / ".claude" / "CLAUDE.md"
    yield "AGENTS.md holds its rules", bool(agents), "Copilot and Claude Code have no shared file"
    yield (".claude/CLAUDE.md is a link to AGENTS.md",
           link.is_symlink() and os.readlink(link) == "../AGENTS.md", "for Claude Code")
    yield ".github/copilot-instructions.md is there", bool(copilot), "for Copilot tools without AGENTS.md"
    command = checks_line(agents) or checks_line(copilot)
    yield "a line `- Check:` names its check", bool(command), "loose.sh needs it"
    if agents and copilot:
        yield ("both files name the same check", checks_line(agents) == checks_line(copilot),
               f"{checks_line(agents)} and {checks_line(copilot)}")
    workflow = read(folder / ".github" / "workflows" / "checks.yml")
    yield "a workflow checks every pull request", "pull_request:" in workflow, "copy checks.yml from a sibling"
    if command and workflow:
        yield "that workflow runs the same check", f"run: {command}" in workflow, command
    yield "CODEOWNERS is there", (folder / ".github" / "CODEOWNERS").is_file(), "copy it from a sibling"

    rules = [folder / ".github" / "instructions" / f"{name}.instructions.md" for name in RULES]
    yield ("it has the rules for commits, branches and pull requests",
           all(OWN in read(rule) for rule in rules), "without them, the files in the root count")
    left = [str(path.relative_to(folder)) for path in
            [folder / "AGENTS.md", folder / ".github" / "copilot-instructions.md",
             folder / "README.md", folder / "pyproject.toml", folder / ".gitignore", *rules]
            if TODO.search(read(path))]
    yield "no [TODO] is left in the files that `start` made", not left, ", ".join(left)
    yield ("the README starts with a banner that is there",
           any((folder / path).is_file() for path in
               re.findall(r"!\[[^\]]+\]\(([^)]+)\)", "\n".join(read(folder / "README.md").splitlines()[:1]))),
           "the book-banner skill makes one")


# --- GitHub -----------------------------------------------------------------


def github(path, *more, input=None):
    return json.loads(run("gh", "api", path, *more, input=input) or "null")


def workflows_on_main(book):
    """The text of the two workflows on `main`: only what is there can be required."""
    texts = []
    for name in ["checks.yml", "joins.yml"]:
        try:
            texts.append(run("gh", "api", f"repos/{OWNER}/{book}/contents/.github/workflows/{name}?ref=main",
                             "-H", "Accept: application/vnd.github.raw"))
        except Refused as problem:
            if "404" not in str(problem):
                raise
    return texts


def required(texts):
    """The names of the checks that a pull request gets from these workflows."""
    names = []
    for text in texts:
        jobs = re.split(r"^  ([\w-]+):\s*$", text.partition("\njobs:")[2], flags=re.MULTILINE)[1:]
        for job, body in zip(jobs[::2], jobs[1::2]):
            # A workflow of another repository shows up as `<job here> / <job there>`.
            names.append(f"{job} / check" if re.search(r"^    uses: ", body, re.MULTILINE) else job)
    return sorted(names)


def ruleset(book):
    """The ruleset `main` of a book, or None."""
    for found in github(f"repos/{OWNER}/{book}/rulesets"):
        if found["name"] == "main":
            return github(f"repos/{OWNER}/{book}/rulesets/{found['id']}")
    return None


def split_rules(rules):
    """Return the rules without the required checks, and the names of those checks."""
    others = sorted((rule for rule in rules["rules"] if rule["type"] != "required_status_checks"),
                    key=lambda rule: rule["type"])
    names = sorted(check["context"] for rule in rules["rules"] if rule["type"] == "required_status_checks"
                   for check in rule["parameters"]["required_status_checks"])
    return others, names


def check_github(book):
    about = github(f"repos/{OWNER}/{book}")
    yield "the repository has a description", bool(about["description"]), "gh repo edit --description"
    yield "the repository is public, as the others are", not about["private"], "a joins check cannot fetch it"
    rules, model = ruleset(book), ruleset("bibliotheca")
    if model is None:
        raise Refused("the root has no ruleset to compare with")
    locked = bool(rules) and rules["enforcement"] == "active"
    yield "`main` is locked", locked, f"book.py lock {book}"
    if locked:
        others, names = split_rules(rules)
        yield ("the lock has the same rules as the root's",
               all(rules[key] == model[key] for key in ["target", "conditions", "bypass_actors"])
               and others == split_rules(model)[0], f"book.py lock {book}")
        wanted = required(workflows_on_main(book))
        yield ("the lock requires every check that runs", names == wanted,
               f"it requires {', '.join(names) or 'none'}, and {', '.join(wanted) or 'none'} run")


def lock(book, write):
    """Give a book the lock of the root, with the checks that this book has on `main`."""
    model, there = ruleset("bibliotheca"), ruleset(book)
    if model is None:
        raise Refused("the root has no ruleset to copy")
    names = required(workflows_on_main(book))
    if not names:
        raise Refused(f"{book} has no workflow on main yet: a lock now would require nothing")
    body = {key: model[key] for key in ["name", "target", "enforcement", "conditions", "bypass_actors"]}
    body["rules"] = json.loads(json.dumps(model["rules"]))
    for rule in body["rules"]:
        if rule["type"] == "required_status_checks":
            old = rule["parameters"]["required_status_checks"]
            rule["parameters"]["required_status_checks"] = [{**old[0], "context": name} for name in names]
    print(f"{'change' if there else 'new'}: the lock on main of {OWNER}/{book}")
    if there:
        print(f"requires now: {', '.join(split_rules(there)[1]) or 'none'}")
    print(f"will require: {', '.join(names)}")
    if not write:
        print("Nothing was changed. Give --write to do it.")
        return
    path = f"repos/{OWNER}/{book}/rulesets" + (f"/{there['id']}" if there else "")
    github(path, "-X", "PUT" if there else "POST", "--input", "-", input=json.dumps(body))
    # Read it back: what GitHub kept is what counts.
    if split_rules(ruleset(book) or {"rules": []})[1] != names:
        raise Refused("GitHub did not keep the checks: look at the ruleset there")
    print("Done, and read back.")


# --- The command line -------------------------------------------------------


def main(arguments=None, root=ROOT):
    parser = argparse.ArgumentParser(description="Set up a book, and check that nothing was forgotten.")
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("start", help="write the files that every book has")
    one.add_argument("book")
    one.add_argument("code", help="the name of its one code file, such as clavis.py")
    two = commands.add_parser("check", help="say what is missing or differs")
    two.add_argument("books", nargs="*", metavar="book")
    two.add_argument("--github", action="store_true", help="look at the settings on GitHub too")
    three = commands.add_parser("lock", help="lock main on GitHub, as in the root")
    three.add_argument("book")
    three.add_argument("--write", action="store_true", help="do it, instead of showing it")
    given = parser.parse_args(arguments)
    try:
        for book in getattr(given, "books", None) or [getattr(given, "book", "a")]:
            if not re.fullmatch(r"[a-z]+(-[a-z]+)*", book):
                raise Refused(f"not the name of a book: {book}")
        if given.command == "start":
            for path in start(root, given.book, given.code):
                print(f"made  {given.book}/{path}")
            print("Every [TODO] in them is for you. `check` fails while one is left.")
            return 0
        if given.command == "lock":
            lock(given.book, given.write)
            return 0
        wrong = 0
        for book in given.books or books_at_work(root):
            if not files_in(root / book):
                raise Refused(f"there are no files in {book}")
            results = list(check_here(root, book))
            if given.github:
                results += check_github(book)
            failed = [(what, detail) for what, good, detail in results if not good]
            print(f"{'FAIL' if failed else 'ok  '}  {book}: {len(results) - len(failed)} of {len(results)}")
            for what, detail in failed:
                print(f"      not so: {what} ({detail})")
            wrong += len(failed)
        return 1 if wrong else 0
    except Refused as problem:
        print(f"Refused: {problem}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
