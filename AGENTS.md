# Bibliotheca

A workspace of separate projects. Every folder is a "book": its own project,
with its own git repository once it has one. These rules apply to all books.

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

## Boundaries

- Stay inside the book you were asked to work on. Ask before changing another.
- Books do not depend on each other's files. Copy what a book needs into it.

## Private data and shared instructions

`familiaris` is the one book that reaches outside its own folder:

- Do not open, search or quote `familiaris/diary.md` or `~/.familiaris` unless
  asked. They hold the user's private diary and figures. Leave them out of
  workspace-wide searches, and never copy anything from them into another book.
- Its `apply` command writes to the user's own agent instructions, which load in
  every book. Leave text between `<!-- familiaris:begin -->` and
  `<!-- familiaris:end -->` alone: `apply` replaces it.
- Do not run its `apply` or `schedule` with `--write` unless asked.

## Git

- The workspace root is a small repository of its own. It tracks only the shared
  files named in `.gitignore`. Books stay in their own repositories: never add
  one to the root, not with `git add -f` and not as a submodule.
- Before any git command that changes something, run
  `git rev-parse --show-toplevel` and check that it prints the folder you mean:
  the book's for a book, the root's for shared files. A book without its own
  `.git` falls through to the root.
- Do not run `git init`, commit or push unless asked.

Before each of these, read its file. Paths start at the bibliotheca root, the
folder that holds `INDEX.md`, also when you were started inside a book.

| Before you | Read |
|---|---|
| Commit | `.github/instructions/commits.instructions.md` |
| Create a branch | `.github/instructions/branches.instructions.md` |
| Open or edit a pull request | `.github/instructions/pull-requests.instructions.md` |

## Working style

- Prefer editing what exists over adding files, and keep changes small.
- Do not invent features, results or tool behaviour. Mark gaps with `[TODO]`.
- Use British spelling in prose. Leave existing file and folder names alone.
- Never commit secrets, `.env` files or local settings.
- Run the book's own check before you finish. If there is none, or you did not
  run it, say so.

## About these files

This file holds the rules. `.claude/CLAUDE.md` is a symlink to it: an `@` import
does not load when Claude Code starts inside a book.
`.github/copilot-instructions.md` points here and repeats the critical rules,
because some Copilot IDEs do not read `AGENTS.md`. Edit this file first.
Rules for one topic go in `.github/instructions/`, with a row in a table above.
