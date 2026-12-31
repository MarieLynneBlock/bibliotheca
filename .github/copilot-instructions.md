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
- The root is public. Nothing private goes into the index or the rules.
- Commit and push a book's work from inside that book. Check
  `git rev-parse --show-toplevel` first. If a book has no `.git` yet, stop and
  ask, because git would act on the root.
- Do not open, search or quote `~/.bibliotheca` unless asked, and never copy
  anything from it into a repository. It holds everything an agent read and wrote.
- Do not open, search or quote `familiaris/diary.md` or `~/.familiaris` unless
  asked: they are private. Do not run that book's `apply` or `schedule` with
  `--write` unless asked, and leave text between `familiaris:begin` and
  `familiaris:end` markers alone.
- Do not run `git init`, commit or push unless asked. No AI attribution in
  commit messages or pull requests.
- `main` is locked in every repository. A change reaches it through a pull request
  whose checks passed. Never go around this, and never merge one yourself.
- Before you commit, create a branch or open a pull request, read the file for it
  in `.github/instructions/` at the root.
- Before you start, publish or draw a banner for a book, read the skill for it in
  `.github/skills/` at the root.
- Run the book's own check before you finish. If there is none, or you did not run
  it, say so.
- Do not invent features or results. Mark gaps with `[TODO]`.
