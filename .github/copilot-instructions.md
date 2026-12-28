# Bibliotheca

The full instructions are in [AGENTS.md](../AGENTS.md). Read that file before
you start, unless it is already in your context.

The critical rules, for tools that cannot open it:

- Every folder is a separate project, called a book. Stay inside the one you
  were asked to work on. Its own instructions win over these.
- `INDEX.md` lists each book's purpose and status. An empty folder is a reserved
  name: do not add files to it unless asked.
- Every book always gets its own git repository and its own GitHub remote. The
  root is a separate repository for the shared files only. Never add a book to
  it: not by force, not as a submodule or subtree, not by changing `.gitignore`.
- Commit and push a book's work from inside that book. Check
  `git rev-parse --show-toplevel` first. If a book has no `.git` yet, stop and
  ask, because git would act on the root.
- Do not open, search or quote `familiaris/diary.md` or `~/.familiaris` unless
  asked: they are private. Do not run that book's `apply` or `schedule` with
  `--write` unless asked, and leave text between `familiaris:begin` and
  `familiaris:end` markers alone.
- Do not run `git init`, commit or push unless asked. No AI attribution in
  commit messages.
- Do not invent features or results. Mark gaps with `[TODO]`.
