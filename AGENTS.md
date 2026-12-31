# Bibliotheca

A workspace of separate projects. Every book folder is its own project, called a
"book". These rules apply to all books.

## Repositories

- Every book always gets its own git repository and its own GitHub remote. The
  rules in `INDEX.md` say when. Until then its work is not committed anywhere,
  and never to the root.
- The root is a separate, public repository, `MarieLynneBlock/bibliotheca`. It
  tracks only the shared files named in `.gitignore`, never a book's files.
  Anyone can read it, so nothing private goes into the index or these rules.
- Never add a book to the root: not with `git add -f`, not as a submodule or
  subtree, and not by loosening `.gitignore`. Never point a book at the root's
  remote.
- Commit and push a book's work from inside that book. Commit to the root only
  for shared files.
- `sync.sh` clones or updates every book linked in `README.md`. When a book gets
  its GitHub repository, add its link there.

## Before you work

1. Work out which book the task belongs to. If it is unclear, ask.
2. Read [INDEX.md](INDEX.md) for what the book is for and whether it is open.
3. Read the book's `README.md` and its own instructions, if they exist:
   `AGENTS.md`, `CLAUDE.md` or `.github/copilot-instructions.md`. Most tools do
   not load these for you when you start from the workspace root.

A book's own instructions win over this file.

## The index

- `INDEX.md` is the source of truth for a book's status, purpose and tagline.
  Do not repeat that information here or in other files.
- An empty folder is a reserved name, not a broken project. Do not add files to
  a book listed under Forbidden or Dreams unless asked to work on that book.
- A new idea gets one line in `INDEX.md`, not a new folder or repository.
- Change a book's status only when asked.
- A book that is worked on is listed as on the shelf or open. Catena's check fails when
  the README links a book, or a folder has files in it, while the index says otherwise.

## Boundaries

- Stay inside the book you were asked to work on. Ask before changing another.
- Books do not depend on each other's files. Copy what a book needs into it.
- A copy must not fall behind without anyone noticing. When a book keeps a copy of
  another book's file, say so in its README, and add the pair to the copies that
  Catena compares.

## Private data and shared instructions

The tools of the loop keep what they produce in `~/.bibliotheca`, one folder for each
book: logs, runs, letters and confessions. It is outside every repository, so that a new
clone loses nothing.

- Do not open, search or quote `~/.bibliotheca` unless asked. It holds everything an
  agent read and wrote. Leave it out of workspace-wide searches, and never copy
  anything from it into a repository.
- A tool never keeps its results inside its own repository by default. A book that
  starts to produce something gets a folder there, and a `<BOOK>_HOME` variable to
  move it.

`familiaris` reaches outside its own folder in more ways:

- Do not open, search or quote `familiaris/diary.md` or `~/.familiaris` unless
  asked. They hold the user's private diary and figures. Leave them out of
  workspace-wide searches, and never copy anything from them into another book.
- Its `apply` command writes to the user's own agent instructions, which load in
  every book. Leave text between `<!-- familiaris:begin -->` and
  `<!-- familiaris:end -->` alone: `apply` replaces it.
- Do not run its `apply` or `schedule` with `--write` unless asked.

## Git

- Before any git command that changes something, run
  `git rev-parse --show-toplevel` and check that it prints the folder you mean:
  the book's for a book, the root's for shared files. If a book has no `.git`
  yet, git falls through to the root: stop and ask, do not commit there.
- Do not run `git init`, commit or push unless asked.
- `main` is locked in every repository. A change reaches it through a pull request
  whose checks passed: the book's own tests, the joins, and no AI tool listed as a
  contributor. A change to the checks or to the rules for agents also needs the owner's
  review: `.github/CODEOWNERS` in each book lists those files. Never go around this,
  and never merge a pull request yourself.
- An agent that works without supervision is started with `loose.sh`, on a fresh clone
  of one book. Inside it, the rules above still hold, with one difference: commit your
  work on the branch you are on, because only what is committed is taken. Do not push,
  and do not change the files that say when the task is done.
- After a change to `loose.sh`, run `python3 -m unittest discover .github/tests` in the root. A
  change to what the fence keeps out, or to what the work may not touch, needs a test
  that tries to get past it. Run the same tests after a change to `.github/book.py` or to a
  script of a skill.
- A task for `loose.sh` needs a check that fails before the work. Write that check
  before the run, never during it.

Before each of these, read its file. Paths start at the bibliotheca root, the
folder that holds `INDEX.md`, also when you were started inside a book.

| Before you | Read |
|---|---|
| Commit | `.github/instructions/commits.instructions.md` |
| Create a branch | `.github/instructions/branches.instructions.md` |
| Open or edit a pull request | `.github/instructions/pull-requests.instructions.md` |
| Start, plan or build a new book | `.github/skills/new-book/SKILL.md` |
| Put a book on GitHub, or check its set-up | `.github/skills/publish-book/SKILL.md` |
| Make or change a banner | `.github/skills/book-banner/SKILL.md` |

## Working style

- Prefer editing what exists over adding files, and keep changes small.
- Do not invent features, results or tool behaviour. Mark gaps with `[TODO]`.
- Use British spelling in prose. Leave existing file and folder names alone.
- Never commit secrets, `.env` files or local settings.
- Run the book's own check before you finish. If there is none, or you did not
  run it, say so.
- After a change to what a book writes for another book, or to a file that another
  book keeps a copy of, also run `uv run catena.py check --books ..` from
  `catena-aurea`. It runs the books by their command lines, without a model, and
  changes none of them. When a new book joins the chain, its step goes there.

## The tools of the loop

The books that are run in a chain share three habits, so that a chain never has to read
text that was written for people:

- Exit codes: 0 when the tool did its work, 1 when it did its work and found what it
  looks for, 2 when it refused or could not do it. A tool that looks for nothing has
  no 1.
- With `--json`, a tool prints one object with a `format` name, a `result` and the same
  fields every time. A problem is in it too. A change to those fields needs a new name.

- One id for each piece of work. The loop that runs the agent makes it: it is the `run`
  in every line of its log. Every tool that writes about that run copies it as `work`.
  No tool makes an id of its own for a run, and a format that is new or gets a new
  version carries `work` from the start.

Each book's README says what its own codes and fields mean.

## About these files

This file holds the rules. `.claude/CLAUDE.md` is a symlink to it: an `@` import
does not load when Claude Code starts inside a book.
`.github/copilot-instructions.md` points here and repeats the critical rules,
because some Copilot IDEs do not read `AGENTS.md`. Edit this file first.
Rules for one topic go in `.github/instructions/`, with a row in a table above.

Most books have a copy of the three files there. Each has a shared part, which is the
same everywhere, and below the line that starts with `<!-- own:` a part that belongs to
its book: scopes, examples and extra rules. Change the shared part here first, then
copy it into each book that has the files. Catena's check fails for a copy whose shared
part differs, and skips a book without them. In such a book, follow the files here.

Skills are in `.github/skills/` and the agent `book-maker` is in `.github/agents/`. That is
where Copilot looks. Claude Code looks in `.claude/skills/` and `.claude/agents/`, which
hold links to the same files. A new one needs a link there too. They load only in a session
that starts in the root, because a book is a repository of its own.
