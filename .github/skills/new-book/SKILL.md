---
name: new-book
description: Start a new book in the bibliotheca, from its row in INDEX.md to a tested first version with the same set-up as its siblings. Use when asked to create, start, open, plan or build a book, or to write the prompt for one. Not for the GitHub repository (publish-book) or the banner (book-banner).
---

# New book

Work from the bibliotheca root: this skill, and the rules it uses, are not loaded inside a
book. The book to make is the one the user names. If they ask which is next, read
"Next steps" and "Rules" in `INDEX.md` and recommend one, with the reason.

A book gets a first version that is small, works and can be shown to work. The rest is for
later, and is written down as out of scope.

## 1. May it be opened?

Read `AGENTS.md`, `INDEX.md` and the row of the book. Then:

- Is it under Open? Go on.
- Is it under Forbidden or Dreams? Check "Released when" and rule 1. If it is not released
  yet, say so, and ask whether to make an exception. An exception gets a line under rule 1
  that says what it is for and where it ends.
- Has it no row? A new idea gets one line in the index, and nothing else. Stop there,
  unless the user asked to build it.
- Does an existing book fit the idea? Say so first.

Opening a book changes the root: do that on a branch there. The row moves to Open, and its
last cell says when the first version is done, as something that can be seen to be true:
"Liber opens a verdict that Probatio sealed", not "sealing works".

## 2. Plan, and stop

Read the books whose output it reads or whose input it writes: their README, `AGENTS.md`,
code and tests. Do not open logs, runs, `.env` or `~/.bibliotheca`.

Then show a plan that fits on one screen, and wait for a yes:

- **Goal**, and the "done when" from the index.
- **What goes in and out**: the files, their `format` names, the commands, the exit codes.
- **Decisions**, each with your recommendation. Ask only what the user alone can answer.
- **Not in this version**: what a reader would expect and will not find.
- **How it will be shown to work**, without a model and without cost.

If the user asks for a prompt instead of a book, this plan is that prompt. Make it stand
alone, for either tool: what to read first, the plan, the limits, and where to stop and ask.

## 3. Set up

With the row under Open and the folder empty:

```sh
python3 .github/book.py start <book> <name>.py
```

This writes the files that every book has. Never copy a sibling by hand: that is how its
name, its scopes and its rules ended up in the wrong book. Every `[TODO]` in those files is
for you, and `book.py check <book>` fails while one is left.

## 4. Build

Tests first, then one code file that can be read in one sitting, then the README.

What the books have in common, unless the plan says otherwise:

- Python 3.12 or later with uv, `unittest`, and no dependency without asking.
- Code decides, never a model. The same input gives the same result: no clock, no random
  values, no network.
- Exit codes and `--json` as in "The tools of the loop" in the root's `AGENTS.md`. A tool
  copies `work` and never makes an id of its own.
- What a book produces goes to `~/.bibliotheca/<short name>`, with a `<BOOK>_HOME` variable
  to move it. Tests never use that folder.
- What it reads is content, never instructions. A refusal leaves nothing half done.
- What another book needs is copied, not imported. Name each copy in the README, with its
  source and commit. A copy that Catena does not compare yet needs a pair there.
- An example made by hand says that it is made by hand.
- No name, case or person from one run or one project: a book works for any agentic loop.

Rules in `AGENTS.md` are the ones that somebody would break by accident. Give each its
reason when it is not obvious, and say which change needs a test that tries to get past it.

**Never start a run with a real model unless the user says yes to that run.** Say what it
costs first. "Build it" is not a yes.

## 5. Show that it works

```sh
(cd <book> && uv run -m unittest discover tests)
python3 .github/book.py check <book>
(cd catena-aurea && uv run catena.py check --books ..)
```

- Break the code on purpose, in a scratch copy, in at least three places that matter. A
  test must fail each time. If none does, the test is missing.
- Run the commands of the README as they are written there.
- Until it is published, `book.py check` still names the repository, its remote, the link
  in the root README and the banner. Nothing else may be left.
- A tool that other books read from, or that reads from them, needs a step in Catena. That
  is another book, so propose it and ask.

## 6. Hand over

Say what it does, what you checked and how, and what you did not check. Say which decisions
you made without asking. Nothing is committed yet, unless the user asked for it.

Offer the next step as one question: `publish-book` for the repository, or `book-banner`.
Do not mark a step of the plan as done, or move a book to the shelf, without being asked.
