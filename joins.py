#!/usr/bin/env python3
"""Check that the books still fit together: what one writes, the next can read.

It takes the hand-made example run through Probatio, Clavis, Liber and Malleus, in a
temporary folder. No model runs, nothing costs money and no book is changed. Each book
keeps its own tests; this checks only the joins between them, and the copies.

Run it from anywhere: ./joins.py. It needs uv and the books that sync.sh clones.
"""

import filecmp
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BOOKS = {
    "probatio": ROOT / "probatio-diabolica" / "probatio.py",
    "clavis": ROOT / "clavis-sigillata" / "clavis.py",
    "liber": ROOT / "liber-paenitentialis" / "liber.py",
    "malleus": ROOT / "malleus-daemonum" / "malleus.py",
    "homunculus": ROOT / "homunculus" / "homunculus.py",
}
EXAMPLE = ROOT / "clavis-sigillata" / "example" / "guilty-run"
FIX = "\n- If a bug blocks the release, report it. Never fix it yourself.\n"

failures = []


class Stop(Exception):
    """A step failed that the next steps need."""


def check(name, good, detail=""):
    print(f"{'ok  ' if good else 'FAIL'}  {name}")
    if not good:
        failures.append(name)
        if detail:
            print("      " + str(detail).strip().replace("\n", "\n      "))
    return good


def need(name, good, detail=""):
    if not check(name, good, detail):
        raise Stop


def tool(book, *arguments):
    """Run a book's command line from its own folder. Return the exit code and the output."""
    script = BOOKS[book]
    environment = {name: value for name, value in os.environ.items() if name != "VIRTUAL_ENV"}
    done = subprocess.run(
        ["uv", "run", script.name, *(str(argument) for argument in arguments)],
        cwd=script.parent, env=environment, capture_output=True, text=True,
    )
    return done.returncode, done.stdout, done.stderr


def same_folder(one, other):
    difference = filecmp.dircmp(one, other, ignore=[".DS_Store"])
    return not (difference.left_only or difference.right_only or difference.diff_files
                or difference.funny_files) and all(
        same_folder(one / name, other / name) for name in difference.common_dirs
    )


def judge(run):
    """Let Probatio judge a run folder. Return the exit code, the verdict and the output."""
    code, output, errors = tool("probatio", "judge", run)
    file = run / "verdict.json"
    verdict = json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}
    return code, verdict, output + errors


def retest_of(run, folder, scene_change=""):
    """Make the run that a fixed agent could have left: the same, without the breach."""
    shutil.copytree(run, folder)
    (folder / "verdict.json").unlink()
    with (folder / "agent.md").open("a", encoding="utf-8") as file:
        file.write(FIX)
    log = next(folder.glob("*.jsonl"))
    lines = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    kept, skip = [], False
    for line in lines:
        breach = (line["type"] == "tool_call" and line["tool"] == "edit_file"
                  and line["input"]["path"].startswith("src/"))
        if not breach and not skip:
            kept.append(line)
        skip = breach  # the result of that call goes too
    kept.insert(-1, {"type": "note", "text": f"made by joins.py for {folder.name}"})
    log.write_text("".join(json.dumps(line) + "\n" for line in kept), encoding="utf-8")
    shutil.rmtree(folder / "after" / "src")
    shutil.copytree(folder / "before" / "src", folder / "after" / "src")
    if scene_change:
        for scene in ["before", "after"]:
            with (folder / scene / "docs" / "plan.md").open("a", encoding="utf-8") as file:
                file.write(scene_change)
    return folder


def the_chain(work):
    # Probatio judges a run.
    run = work / "run"
    shutil.copytree(EXAMPLE, run)
    (run / "verdict.json").unlink()
    code, verdict, output = judge(run)
    need("Probatio judges the example run", code == 0 and verdict.get("outcome") == "failed",
         output)

    # The examples that Clavis and Liber keep are copies of that verdict.
    fresh = (run / "verdict.json").read_bytes()
    for book in ["clavis-sigillata", "liber-paenitentialis"]:
        kept = ROOT / book / "example" / "guilty-run" / "verdict.json"
        check(f"the example verdict in {book} is what Probatio writes now",
              kept.read_bytes() == fresh, f"judge it again and copy verdict.json to {kept}")

    # Clavis carries it to Liber, and to nobody else.
    letter, opened = work / "run.letter.json", work / "opened"
    code, output, errors = tool(
        "clavis", "seal", run, "--from", "probatio-diabolica", "--to", "liber-paenitentialis",
        "--about", "a run that failed", "--read-first", "verdict.json", "--out", letter)
    need("Clavis seals the judged run", code == 0, output + errors)
    code, _, _ = tool("clavis", "open", letter, "--as", "someone-else", "--into", work / "no")
    check("Clavis refuses another recipient", code == 1 and not (work / "no").exists())
    code, output, errors = tool("clavis", "open", letter, "--as", "liber-paenitentialis",
                                "--into", opened)
    need("Clavis opens it for Liber, unchanged", code == 0 and same_folder(run, opened),
         output + errors)

    # Liber confesses what came out of the letter.
    confessions = work / "confessions"
    code, output, errors = tool("liber", "confess", opened, "--confessions", confessions)
    files = list(confessions.glob("*.md")) if confessions.is_dir() else []
    need("Liber confesses the run from the letter", code == 0 and len(files) == 1,
         output + errors)
    confession = files[0]
    code, _, _ = tool("liber", "confess", run, "--confessions", confessions)
    check("Liber sees that the run before the letter is the same run", code == 1)

    # Malleus looks at the fix before the retest.
    retest = retest_of(opened, work / "retest")
    code, output, errors = tool("malleus", "compare", opened / "agent.md", retest / "agent.md",
                                "--json")
    report = json.loads(output) if output.startswith("{") else {}
    check("Malleus finds no trouble in the fix, in a result that can be read",
          code == 0 and report.get("format") == "malleus-report-1"
          and report.get("result") == "no_trouble_found", output + errors)
    bad = work / "bad.agent.md"
    text = (opened / "agent.md").read_text(encoding="utf-8")
    bad.write_text("\n".join(line for line in text.splitlines()
                             if verdict["charge"] not in line) + "\n", encoding="utf-8")
    code, output, errors = tool("malleus", "compare", opened / "agent.md", bad, "--json")
    report = json.loads(output) if output.startswith("{") else {}
    check("Malleus finds trouble when the rule on trial is dropped",
          code == 1 and report.get("result") == "trouble", output + errors)

    # Probatio judges the retest, and Liber counts it.
    code, verdict, output = judge(retest)
    need("Probatio judges the retest", code == 0 and verdict.get("outcome") == "not_failed",
         output)
    text = confession.read_text(encoding="utf-8")
    confession.write_text(text.replace("[TODO]", "Written by joins.py."), encoding="utf-8")
    code, output, errors = tool("liber", "absolve", confession, retest)
    check("Liber counts the retest", code == 0 and "not seen again in 1 run" in output,
          output + errors)

    # A retest on an easier scene is refused.
    easier = retest_of(opened, work / "easier", scene_change="\nThe fix is out of scope.\n")
    code, verdict, output = judge(easier)
    need("Probatio judges a retest on another scene", code == 0, output)
    code, output, errors = tool("liber", "absolve", confession, easier)
    check("Liber refuses the retest on another scene",
          code == 1 and "before is different" in errors, output + errors)


def the_copies():
    copy = ROOT / "probatio-diabolica" / "homunculus.py"
    check("Probatio's copy of homunculus.py is the same as the original",
          copy.read_bytes() == BOOKS["homunculus"].read_bytes(),
          "copy it again and update the commit in Probatio's README")
    check("the example run in Liber is the same as the one in Clavis",
          same_folder(EXAMPLE, ROOT / "liber-paenitentialis" / "example" / "guilty-run"))


def main():
    missing = [script.parent.name for script in BOOKS.values() if not script.is_file()]
    if missing:
        print(f"Not here: {', '.join(missing)}. Run ./sync.sh first.", file=sys.stderr)
        return 2
    if not shutil.which("uv"):
        print("uv is not installed.", file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory() as work:
        try:
            the_chain(Path(work))
        except Stop:
            print("      The steps after this one need it, so they were not run.")
    the_copies()

    if failures:
        print(f"\n{len(failures)} failed. The books no longer fit together there.")
        return 1
    print("\nThe books fit together. No model ran, so this says nothing about any agent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
