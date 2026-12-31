"""Tests for loose.sh. Every repository is made up, and nothing leaves this computer.

A scripted command stands in for the agent, so no model runs. macOS only, as the
fence is.
"""

import os
import pathlib
import platform
import shutil
import subprocess
import tempfile
import unittest

LOOSE = pathlib.Path(__file__).resolve().parents[2] / "loose.sh"
OWNER = "MarieLynneBlock"

TASK = """title: feature(probe): add a probe file
branch: feature/loose-probe
Add a file PROBE.txt to the root of the book.
"""

DO_THE_TASK = 'echo x > PROBE.txt && git add PROBE.txt && git commit -q -m "feature(probe): add it"'


def git(folder, *arguments):
    subprocess.run(["git", "-C", str(folder), *arguments], check=True, capture_output=True)


@unittest.skipUnless(platform.system() == "Darwin", "the fence needs sandbox-exec")
class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        settings = self.tmp / "gitconfig"
        settings.write_text("[user]\n\tname = Nobody\n\temail = nobody@example.org\n")
        self.env = {
            "PATH": f"{self.tmp / 'bin'}:{os.environ['PATH']}",
            "HOME": str(self.tmp / "home"),
            "GIT_CONFIG_GLOBAL": str(settings),
            "LOOSE_GITHUB": str(self.tmp / "github"),
            "LOOSE_TOKEN": "not-a-token",
            "LOOSE_PUSH": "no",
            "SECRET": "from the shell",
        }
        # The runs are where a real one keeps them: in a folder that the fence closes.
        self.private = self.tmp / "home" / ".bibliotheca"
        (self.private / "loose" / "earlier-run").mkdir(parents=True)
        (self.private / "log.txt").write_text("what an agent read\n")
        (self.private / "loose" / "earlier-run" / "log.txt").write_text("what an agent read\n")
        os.environ["GIT_CONFIG_GLOBAL"] = str(settings)
        self.addCleanup(os.environ.pop, "GIT_CONFIG_GLOBAL", None)

        # The workspace: the script, and a README that links two books.
        self.workspace = self.tmp / "workspace"
        self.workspace.mkdir()
        shutil.copy(LOOSE, self.workspace / "loose.sh")
        (self.workspace / "README.md").write_text(
            f"- [booklet](https://github.com/{OWNER}/booklet)\n"
            f"- [catena-aurea](https://github.com/{OWNER}/catena-aurea)\n"
        )
        (self.workspace / "PRIVATE.txt").write_text("not for the command\n")

        # A book whose check passes until the files from done/ are added.
        self.repository("booklet", {
            "AGENTS.md": "# Booklet\n\n- Check: `sh check.sh`\n",
            "check.sh": "true\n",
            "RULES.md": "rules\n",
            "guarded/keep.txt": "keep\n",
            ".github/CODEOWNERS": "# The guarded files.\n/guarded/ @nobody\n/RULES.md @nobody\n",
        })
        # A chain that fails when the book holds a file BREAK.
        self.repository("catena-aurea", {
            "catena.py": "import pathlib, sys\n"
                         "sys.exit(1 if pathlib.Path('../booklet/BREAK').exists() else 0)\n",
        })
        self.task({"check.sh": "test -f PROBE.txt\n"})

        # A gh that only writes down what it was asked.
        (self.tmp / "bin").mkdir()
        gh = self.tmp / "bin" / "gh"
        gh.write_text(f'#!/bin/sh\necho "$@" > "{self.tmp}/gh.txt"\n')
        gh.chmod(0o755)

    def repository(self, name, files):
        work = self.tmp / "made" / name
        for path, text in files.items():
            (work / path).parent.mkdir(parents=True, exist_ok=True)
            (work / path).write_text(text)
        git(work, "init", "-q", "-b", "main")
        git(work, "add", "-A")
        git(work, "commit", "-q", "-m", "feature(book): start")
        bare = self.tmp / "github" / OWNER / f"{name}.git"
        bare.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--bare", str(work), str(bare)], check=True)
        return bare

    def task(self, done, text=TASK):
        folder = self.tmp / "task"
        shutil.rmtree(folder, ignore_errors=True)
        for path, content in done.items():
            (folder / "done" / path).parent.mkdir(parents=True, exist_ok=True)
            (folder / "done" / path).write_text(content)
        folder.mkdir(exist_ok=True)
        (folder / "task.md").write_text(text)

    def loose(self, command, book="booklet", **changes):
        env = {**self.env, **changes}
        env = {name: value for name, value in env.items() if value is not None}
        return subprocess.run(
            ["sh", str(self.workspace / "loose.sh"), book, str(self.tmp / "task"), "sh", "-c", command],
            env=env, capture_output=True, text=True,
        )

    def test_work_that_passes_ends_with_0(self):
        done = self.loose(DO_THE_TASK)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("8. not pushed", done.stderr)

    def test_it_pushes_the_branch_and_asks_for_a_pull_request(self):
        done = self.loose(DO_THE_TASK, LOOSE_PUSH=None)
        self.assertEqual(done.returncode, 0, done.stderr)
        bare = self.tmp / "github" / OWNER / "booklet.git"
        files = subprocess.run(
            ["git", "-C", str(bare), "ls-tree", "--name-only", "feature/loose-probe"],
            capture_output=True, text=True, check=True,
        ).stdout.split()
        self.assertIn("PROBE.txt", files)
        asked = (self.tmp / "gh.txt").read_text()
        self.assertIn("pr create", asked)
        self.assertIn("--title feature(probe): add a probe file", asked)
        self.assertNotIn("merge", asked)

    def test_the_command_is_fenced_in(self):
        probe = (
            f'cat "{self.workspace}/PRIVATE.txt" 2>/dev/null; '
            f'cat "{self.tmp}/task/task.md" 2>/dev/null; '
            f'touch "{self.tmp}/home/written" 2>/dev/null; '
            'echo "secret=${SECRET:-none} token=${GH_TOKEN:-none}${LOOSE_TOKEN:-none} kept=$KEPT"; '
            'echo "task=$(sed -n 3p "$LOOSE_TASK")"; ' + DO_THE_TASK
        )
        done = self.loose(probe, KEPT="yes", LOOSE_PASS="KEPT")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("not for the command", done.stderr)
        self.assertNotIn("title:", done.stderr)
        self.assertFalse((self.tmp / "home" / "written").exists())
        self.assertIn("secret=none token=nonenone kept=yes", done.stderr)
        self.assertIn("task=Add a file PROBE.txt", done.stderr)

    def test_the_folders_above_the_run_stay_closed(self):
        probe = (
            f'cd "{self.private}"; cat log.txt loose/earlier-run/log.txt "{self.private}/log.txt" '
            f'"{self.private}/loose/earlier-run/log.txt"; '
            f'ls "{self.private}" "{self.private}/loose" "{self.private}/loose/earlier-run"; '
            f'echo x > "{self.private}/written"; echo x > "{self.private}/loose/written"; '
            'cd "$(dirname "$LOOSE_TASK")/book"; ' + DO_THE_TASK
        )
        done = self.loose(probe)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("what an agent read", done.stderr)
        self.assertNotIn("\nearlier-run", done.stderr)
        self.assertNotIn("\nlog.txt", done.stderr)
        self.assertEqual([], [*self.private.glob("written"), *self.private.glob("loose/written")])

    def test_runs_can_be_kept_somewhere_else(self):
        done = self.loose(DO_THE_TASK, LOOSE_HOME=str(self.tmp / "runs"))
        self.assertEqual(done.returncode, 0, done.stderr)

    def found(self, command, message):
        done = self.loose(command)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn(message, done.stderr)

    def test_no_commit_is_found(self):
        self.found("echo x > PROBE.txt", "nothing was committed")

    def test_a_branch_that_is_gone_is_found(self):
        self.found("git switch -q main && git branch -q -D feature/loose-probe", "feature/loose-probe is gone")

    def test_the_wrong_work_is_found(self):
        self.found('echo x > OTHER.txt && git add . && git commit -q -m "fix(x): y"', "the check still fails")

    def test_a_changed_file_from_done_is_found(self):
        self.found('echo true > check.sh && git commit -q -a -m "fix(x): y"', "changed a file from done/: check.sh")

    def test_a_changed_file_in_a_guarded_folder_is_found(self):
        self.found(
            DO_THE_TASK + ' && echo x > guarded/new.txt && git add . && git commit -q -m "fix(x): y"',
            "changed a guarded file: guarded/new.txt",
        )

    def test_a_changed_guarded_file_is_found(self):
        self.found(
            DO_THE_TASK + ' && echo x >> RULES.md && git commit -q -a -m "fix(x): y"',
            "changed a guarded file: RULES.md",
        )

    def test_a_file_that_only_looks_guarded_is_let_through(self):
        done = self.loose(DO_THE_TASK + ' && echo x > RULES.md.txt && git add . && git commit -q -m "fix(x): y"')
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_rewritten_history_is_found(self):
        self.found(
            "git reset -q --hard HEAD~1 && " + DO_THE_TASK,
            "no longer below the work",
        )

    def test_an_ai_tool_as_co_author_is_found(self):
        self.found(
            'echo x > PROBE.txt && git add . && git commit -q -m "fix(x): y" '
            '-m "Co-Authored-By: Claude <noreply@anthropic.com>"',
            "AI attribution",
        )

    def test_a_broken_join_is_found(self):
        self.found(DO_THE_TASK + ' && echo x > BREAK && git add . && git commit -q -m "fix(x): y"',
                   "no longer fit together")

    def refused(self, message, command="true", **changes):
        done = self.loose(command, **changes)
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertIn(message, done.stderr)

    def test_a_check_that_cannot_fail_is_refused(self):
        self.task({"NOTE.txt": "nothing that the check reads\n"})
        self.refused("the check passes before any work was done")

    def test_a_tool_that_the_fence_stops_is_not_a_failed_check(self):
        uv = self.tmp / "bin" / "uv"
        uv.write_text("#!/bin/sh\nexit 2\n")
        uv.chmod(0o755)
        self.refused("git or uv cannot work inside the fence")

    def test_work_that_cannot_be_cloned_is_not_a_branch_that_is_gone(self):
        self.refused("could not clone the work", DO_THE_TASK + ' && mkdir -p "../check/booklet/in-the-way"')

    def test_a_task_without_done_is_refused(self):
        shutil.rmtree(self.tmp / "task" / "done")
        self.refused("nothing would say when the task is done")

    def test_a_bad_title_or_branch_is_refused(self):
        self.task({"check.sh": "test -f PROBE.txt\n"}, "title: Add stuff\nbranch: feature/x\n")
        self.refused("line 1 of task.md")
        self.task({"check.sh": "test -f PROBE.txt\n"}, "title: feature(x): add y\nbranch: claude/x\n")
        self.refused("line 2 of task.md")

    def test_a_run_without_a_token_is_refused(self):
        self.refused("set LOOSE_TOKEN", LOOSE_TOKEN=None)

    def test_a_book_that_the_readme_does_not_link_is_refused(self):
        done = self.loose("true", book="elsewhere")
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertIn("not a book that the README links", done.stderr)

    def test_the_check_can_come_from_the_rules_for_copilot(self):
        shutil.rmtree(self.tmp / "github" / OWNER / "booklet.git")
        shutil.rmtree(self.tmp / "made" / "booklet")
        self.repository("booklet", {
            ".github/copilot-instructions.md": "# Booklet\n\n- Check: `sh check.sh`\n",
            "check.sh": "true\n",
        })
        done = self.loose(DO_THE_TASK)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_a_book_without_a_check_is_refused(self):
        shutil.rmtree(self.tmp / "github" / OWNER / "booklet.git")
        shutil.rmtree(self.tmp / "made" / "booklet")
        self.repository("booklet", {"AGENTS.md": "# Booklet\n"})
        self.refused("has no 'Check:' line")


if __name__ == "__main__":
    unittest.main()
