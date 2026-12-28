# Bibliotheca

The full instructions are in [AGENTS.md](../AGENTS.md). Read that file before
you start, unless it is already in your context.

The critical rules, for tools that cannot open it:

- Every folder is a separate project, called a book. Stay inside the one you
  were asked to work on. Its own instructions win over these.
- `INDEX.md` lists each book's purpose and status. An empty folder is a reserved
  name: do not add files to it unless asked.
- The workspace root is a repository for the shared files only. Each book has its
  own: never add a book to the root, not by force and not as a submodule.
- Do not open, search or quote `familiaris/diary.md` or `~/.familiaris` unless
  asked: they are private. Do not run that book's `apply` or `schedule` with
  `--write` unless asked, and leave text between `familiaris:begin` and
  `familiaris:end` markers alone.
- Do not run `git init`, commit or push unless asked. No AI attribution in
  commit messages.
- Do not invent features or results. Mark gaps with `[TODO]`.
