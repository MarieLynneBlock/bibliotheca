"""Tests for book.py. Every book is made up, `gh` is a script, and nothing leaves this computer."""

import contextlib
import importlib.util
import io
import json
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("book", HERE / "book.py")
book = importlib.util.module_from_spec(spec)
spec.loader.exec_module(book)

INDEX = """# Index
## On the shelf
| Book | Means | Holds | Tagline |
|---|---|---|---|
| `clavis-sigillata` | The sealed key | Letters | One *door*. |
## Open
| Book | Means | Holds | Tagline | First version is done when |
|---|---|---|---|---|
| `liber-novus` | The new book | Tests of a new book | Brand *new*. | It works |
## Forbidden, in reading order
| `custos-liminis` | Guardian | Lists | Wipe your *feet*. | Later |
"""
CHECKS = """name: Checks
on:
  pull_request:
jobs:
  tests:
    runs-on: ubuntu-latest
    steps:
      - run: uv run -m unittest discover tests
  attribution:
    runs-on: ubuntu-latest
"""
JOINS = """name: Joins
on:
  pull_request:
jobs:
  joins:
    uses: MarieLynneBlock/catena-aurea/.github/workflows/joins.yml@main
"""
AGENTS = """# Clavis Sigillata

- Check a whole letter first. This is a rule, not the command.
- Check: `uv run -m unittest discover tests`

## Before you

The paths start at the folder that holds `clavis.py`.
"""


def git(folder, *arguments):
    subprocess.run(["git", "-c", "user.name=Nobody", "-c", "user.email=nobody@example.org",
                    "-C", str(folder), *arguments], check=True, capture_output=True)


class Case(unittest.TestCase):
    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.write("INDEX.md", INDEX)
        self.write("README.md", "- [liber-novus](https://github.com/MarieLynneBlock/liber-novus)\n")
        for name in book.RULES:
            self.write(f".github/instructions/{name}.instructions.md",
                       f"# {name}\n\nShared.\n\n{book.OWN} what follows is its own. -->\n\nOnly of the root.\n")
        git(self.root, "init", "-q", "-b", "main")
        for path, text in {"AGENTS.md": AGENTS, ".github/CODEOWNERS": "/tests/ @MarieLynneBlock\n",
                           ".gitignore": "# Letters\nletters/\n\n# Secrets\n.env\n",
                           ".github/workflows/checks.yml": CHECKS}.items():
            self.write(f"clavis-sigillata/{path}", text)
        model = self.root / "clavis-sigillata"
        git(model, "init", "-q", "-b", "main")
        git(model, "add", "-A")
        git(model, "commit", "-q", "-m", "x")

    def write(self, path, text):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
        return file

    def main(self, *arguments):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = book.main(list(arguments), self.root)
        return code, out.getvalue() + err.getvalue()

    def finished(self):
        """A book with nothing left to do."""
        self.assertEqual(self.main("start", "liber-novus", "liber.py")[0], 0)
        folder = self.root / "liber-novus"
        for file in folder.rglob("*"):
            if file.is_file() and not file.is_symlink():
                file.write_text(file.read_text(encoding="utf-8").replace("[TODO]", "Done."), encoding="utf-8")
        self.write("liber-novus/.github/assets/banner.svg", "<svg/>")
        readme = folder / "README.md"
        readme.write_text("# ![Liber Novus](.github/assets/banner.svg)\n", encoding="utf-8")
        git(folder, "init", "-q", "-b", "main")
        git(folder, "remote", "add", "origin", "git@github.com:MarieLynneBlock/liber-novus.git")
        return folder


class Start(Case):
    def test_it_writes_a_book_with_nothing_of_another_one(self):
        code, said = self.main("start", "liber-novus", "liber.py")
        self.assertEqual(code, 0, said)
        folder = self.root / "liber-novus"
        self.assertEqual(os.readlink(folder / ".claude" / "CLAUDE.md"), "../AGENTS.md")
        self.assertIn("holds `liber.py`", (folder / "AGENTS.md").read_text())
        self.assertEqual((folder / ".github/workflows/checks.yml").read_text(), CHECKS)
        everything = "".join(file.read_text() for file in folder.rglob("*") if file.is_file())
        for foreign in ["clavis", "Clavis", "letters/", "Only of the root"]:
            self.assertNotIn(foreign, everything)
        rule = (folder / ".github/instructions/commits.instructions.md").read_text()
        self.assertTrue(rule.startswith("# commits\n\nShared.\n\n<!-- own:"))

    def test_it_copies_from_main_and_not_from_unfinished_work(self):
        model = self.root / "clavis-sigillata"
        git(model, "switch", "-q", "-c", "feature/half")
        self.write("clavis-sigillata/.github/workflows/checks.yml", "half a change")
        git(model, "commit", "-q", "-a", "-m", "x")
        self.main("start", "liber-novus", "liber.py")
        self.assertEqual((self.root / "liber-novus/.github/workflows/checks.yml").read_text(), CHECKS)

    def test_it_refuses_a_book_that_is_not_open(self):
        for name in ["custos-liminis", "clavis-sigillata", "nemo", "../nemo", "a/b"]:
            code, said = self.main("start", name, "x.py")
            self.assertEqual(code, 2, said)
        self.assertFalse((self.root / "custos-liminis").exists())

    def test_it_never_writes_over_anything(self):
        file = self.write("liber-novus/README.md", "mine")
        self.assertEqual(self.main("start", "liber-novus", "liber.py")[0], 2)
        self.assertEqual(file.read_text(), "mine")
        self.assertEqual(len(list(file.parent.iterdir())), 1)

    def test_a_missing_part_leaves_no_half_book(self):
        self.write(".github/instructions/commits.instructions.md", "no line that divides it")
        self.assertEqual(self.main("start", "liber-novus", "liber.py")[0], 2)
        self.assertFalse((self.root / "liber-novus").exists())

    def test_the_code_file_stays_in_the_book(self):
        for name in ["../x.py", "x", "X.py", "a b.py"]:
            self.assertEqual(self.main("start", "liber-novus", name)[0], 2)


class Check(Case):
    def test_a_finished_book_passes(self):
        self.finished()
        code, said = self.main("check", "liber-novus")
        self.assertEqual(code, 0, said)

    def test_a_new_book_is_not_finished(self):
        self.main("start", "liber-novus", "liber.py")
        code, said = self.main("check", "liber-novus")
        self.assertEqual(code, 1)
        for part in ["its own git repository", "[TODO]", "banner"]:
            self.assertIn(part, said)

    def test_each_thing_that_goes_missing_is_found(self):
        def replace(path, old, new):
            def change(folder):
                file = folder / path
                text = file.read_text()
                self.assertIn(old, text)
                file.write_text(text.replace(old, new))
            return change

        def copy_instead_of_link(folder):
            (folder / ".claude/CLAUDE.md").unlink()
            shutil.copy(folder / "AGENTS.md", folder / ".claude/CLAUDE.md")

        changes = {
            "its remote has the same name": lambda folder: git(
                folder, "remote", "set-url", "origin", "git@github.com:MarieLynneBlock/liber-novus-.git"),
            "is a link to AGENTS.md": copy_instead_of_link,
            "both files name the same check": replace(
                ".github/copilot-instructions.md", "unittest discover tests", "unittest"),
            "that workflow runs the same check": replace(
                ".github/workflows/checks.yml", "unittest discover tests", "unittest"),
            "CODEOWNERS": lambda folder: (folder / ".github/CODEOWNERS").unlink(),
            "commits, branches and pull requests": lambda folder: (
                folder / ".github/instructions/branches.instructions.md").unlink(),
            "no [TODO]": replace("pyproject.toml", "Done.", "[TODO]"),
            "a banner that is there": lambda folder: (folder / ".github/assets/banner.svg").unlink(),
            "the root README links it": lambda folder: self.write("README.md", ""),
            "the index lists it": lambda folder: self.write("INDEX.md", INDEX.replace("## Open", "## Dreams")),
        }
        original = self.finished()
        kept = self.root.parent / f"{self.root.name}-kept"
        shutil.copytree(self.root, kept, symlinks=True)
        self.addCleanup(shutil.rmtree, kept, ignore_errors=True)
        for what, change in changes.items():
            with self.subTest(what):
                shutil.rmtree(self.root)
                shutil.copytree(kept, self.root, symlinks=True)
                change(original)
                code, said = self.main("check", "liber-novus")
                self.assertEqual(code, 1)
                self.assertEqual(said.count("not so:"), 1, said)
                self.assertIn(what, said)

    def test_a_rule_that_talks_about_todo_is_not_one(self):
        folder = self.finished()
        with (folder / "AGENTS.md").open("a") as file:
            file.write("- Mark gaps with `[TODO]`.\n")
        self.assertEqual(self.main("check", "liber-novus")[0], 0)

    def test_an_empty_folder_is_a_reserved_name(self):
        (self.root / "liber-novus").mkdir()
        self.assertEqual(self.main("check", "liber-novus")[0], 2)
        self.assertNotIn("liber-novus", self.main("check")[1])


def rules(*names, id=1):
    return {"id": id, "name": "main", "target": "branch", "enforcement": "active",
            "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"]}}, "bypass_actors": [],
            "rules": [{"type": "deletion"},
                      {"type": "required_status_checks", "parameters": {"required_status_checks": [
                          {"context": name, "integration_id": 7} for name in names]}}]}


class GitHub(Case):
    """`gh` is replaced by a function that answers from `self.there` and keeps what was sent."""

    def setUp(self):
        super().setUp()
        self.there = {"bibliotheca": rules("attribution", "tests", "joins / check")}
        self.files = {"checks.yml": CHECKS, "joins.yml": JOINS}
        self.about = {"description": "A book.", "private": False}
        self.sent = []
        real = book.run

        def run(*command, folder=None, input=None):
            if command[0] != "gh":
                return real(*command, folder=folder, input=input)
            path = command[2].removeprefix("repos/MarieLynneBlock/")
            name, _, rest = path.partition("/")
            if input:
                self.sent.append((command[4], path))
                self.there[name] = {**json.loads(input), "id": 1}
                return "{}"
            if rest.startswith("contents/"):
                file = rest.split("/")[-1].split("?")[0]
                if file not in self.files:
                    raise book.Refused("gh api: Not Found (HTTP 404)")
                return self.files[file]
            if rest == "rulesets":
                return json.dumps([self.there[name]] if name in self.there else [])
            return json.dumps(self.there[name] if rest else self.about)

        patch = mock.patch.object(book, "run", run)
        patch.start()
        self.addCleanup(patch.stop)

    def test_the_required_checks_are_the_ones_that_run(self):
        self.assertEqual(book.required([CHECKS, JOINS]), ["attribution", "joins / check", "tests"])
        self.assertEqual(book.required([CHECKS]), ["attribution", "tests"])

    def test_lock_shows_first_and_writes_only_when_told(self):
        code, said = self.main("lock", "liber-novus")
        self.assertEqual((code, self.sent), (0, []), said)
        self.assertEqual(self.main("lock", "liber-novus", "--write")[0], 0)
        self.assertEqual(self.sent, [("POST", "liber-novus/rulesets")])
        made = self.there["liber-novus"]["rules"][1]["parameters"]["required_status_checks"]
        self.assertEqual([check["context"] for check in made], ["attribution", "joins / check", "tests"])
        self.assertEqual({check["integration_id"] for check in made}, {7})

    def test_a_book_without_joins_is_not_asked_for_them(self):
        del self.files["joins.yml"]
        self.main("lock", "liber-novus", "--write")
        self.assertEqual(book.split_rules(self.there["liber-novus"])[1], ["attribution", "tests"])

    def test_a_lock_that_is_there_is_changed_and_not_doubled(self):
        self.there["liber-novus"] = rules("tests")
        self.main("lock", "liber-novus", "--write")
        self.assertEqual(self.sent, [("PUT", "liber-novus/rulesets/1")])

    def test_no_lock_without_a_workflow(self):
        self.files.clear()
        self.assertEqual(self.main("lock", "liber-novus", "--write")[0], 2)
        self.assertEqual(self.sent, [])

    def test_check_finds_what_is_wrong_on_github(self):
        self.finished()
        self.there["liber-novus"] = rules("attribution", "tests", "joins / check")
        self.assertEqual(self.main("check", "--github", "liber-novus")[0], 0)
        self.there["liber-novus"] = rules("attribution", "tests")
        self.about["description"] = None
        code, said = self.main("check", "--github", "liber-novus")
        self.assertEqual((code, said.count("not so:")), (1, 2), said)
        del self.there["liber-novus"]
        self.assertIn("is locked", self.main("check", "--github", "liber-novus")[1])


class Links(unittest.TestCase):
    """Copilot reads .github, Claude Code reads .claude. Both must find the same files."""

    root = HERE.parent

    def test_every_skill_and_agent_is_there_for_both(self):
        skills = sorted(path.parent.name for path in (HERE / "skills").glob("*/SKILL.md"))
        agents = sorted(path.name.removesuffix(".agent.md") for path in (HERE / "agents").glob("*.agent.md"))
        self.assertTrue(skills and agents)
        self.assertEqual(skills, sorted(path.name for path in (self.root / ".claude/skills").iterdir()))
        self.assertEqual(agents, sorted(path.stem for path in (self.root / ".claude/agents").iterdir()))
        pairs = [(HERE / "skills" / name, self.root / ".claude/skills" / name) for name in skills]
        pairs += [(HERE / "agents" / f"{name}.agent.md", self.root / ".claude/agents" / f"{name}.md")
                  for name in agents]
        for file, link in pairs:
            self.assertTrue(link.is_symlink() and link.resolve() == file.resolve(), link)
            text = (file / "SKILL.md" if file.is_dir() else file).read_text(encoding="utf-8")
            self.assertRegex(text, rf"\A---\nname: {link.stem}\ndescription: .{{40,1024}}\n")

    def test_the_agent_names_every_skill(self):
        text = "".join(path.read_text(encoding="utf-8") for path in (HERE / "agents").glob("*.agent.md"))
        for path in (HERE / "skills").glob("*/SKILL.md"):
            self.assertIn(f".github/skills/{path.parent.name}/SKILL.md", text)
            self.assertIn(f".github/skills/{path.parent.name}/SKILL.md", (self.root / "AGENTS.md").read_text())


if __name__ == "__main__":
    unittest.main()
