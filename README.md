# Bibliotheca

A collection of separate projects, called books. This repository holds only the
index and the shared instructions. Each book lives in its own repository.

- [INDEX.md](INDEX.md): what each book is for, and whether it is open
- [AGENTS.md](AGENTS.md): the rules for working in the collection

## Repositories

- [acta-agentium](https://github.com/MarieLynneBlock/acta-agentium)
- [arcanum-artifex](https://github.com/MarieLynneBlock/arcanum-artifex)
- [ars-memoriae](https://github.com/MarieLynneBlock/ars-memoriae)
- [bestiarium-artificis](https://github.com/MarieLynneBlock/bestiarium-artificis)
- [catena-aurea](https://github.com/MarieLynneBlock/catena-aurea)
- [circulus-magicus](https://github.com/MarieLynneBlock/circulus-magicus)
- [clavis-sigillata](https://github.com/MarieLynneBlock/clavis-sigillata)
- [familiaris](https://github.com/MarieLynneBlock/familiaris)
- [grammatica-arcana](https://github.com/MarieLynneBlock/grammatica-arcana)
- [homunculus](https://github.com/MarieLynneBlock/homunculus)
- [lapis-lydius](https://github.com/MarieLynneBlock/lapis-lydius)
- [liber-paenitentialis](https://github.com/MarieLynneBlock/liber-paenitentialis)
- [malleus-daemonum](https://github.com/MarieLynneBlock/malleus-daemonum)
- [probatio-diabolica](https://github.com/MarieLynneBlock/probatio-diabolica)

Run `./sync.sh` to clone every book listed above into this folder, or to update
the ones already here. Git ignores book folders here.

What the tools produce is not in any repository. Logs, runs, letters and confessions
go to `~/.bibliotheca`, one folder for each book, so a new clone loses nothing. To have
them on another computer too, keep that folder in a private repository or in a synced
folder. `sync.sh` does not touch it.

To make a new book, start Claude Code or Copilot in this folder and ask for it, or choose
the agent `book-maker`. It works in three steps, each a skill of its own in
[.github/skills/](.github/skills/): `new-book`, `publish-book` and `book-banner`. The parts
that are the same every time are code:

```sh
python3 .github/book.py check --github    # what is missing in the set-up of the books
python3 .github/book.py start <book> <name>.py
python3 .github/book.py lock <book>       # shows the lock for main, --write sets it
```

To let an agent do one task on one book without supervision, run `loose.sh`:

```sh
LOOSE_TOKEN=... LOOSE_PASS=ANTHROPIC_API_KEY ./loose.sh <book> <task folder> <command>
```

The task folder holds `task.md`, with the title of the pull request, the branch and the
task, and `done/`, with the files that say when the task is done, such as a test. The
script clones the book, sees the book's own check fail with those files, runs the
command in a fence, and then takes only what was committed. The work may not change a
file from `done/` or one that needs the owner's review. The book's check and Catena's
check must pass before the script pushes the branch and opens a pull request. It never
merges. The comment at the top of the script lists the steps and the exit codes.

The book needs a line that starts with ``- Check: ` `` in its `AGENTS.md` or its
`.github/copilot-instructions.md`, or the script refuses it. Each run is kept in
`~/.bibliotheca/loose`. With `LOOSE_PUSH=no` nothing is pushed, but `LOOSE_TOKEN` must
still be set.

The fence keeps the command out of this workspace, `~/.bibliotheca` and the keys in the
home folder, and stops it after `LOOSE_MINUTES`. It does not limit what the command
spends. Give the command its own cap, such as `--max-budget-usd` for `claude -p`, and a
key that has a limit of its own. macOS only.
Its tests: `python3 -m unittest discover .github/tests`. They use made-up
repositories and a scripted command, so no model runs and nothing leaves the computer.
It has run once with a real agent, which built the first version of `ars-memoriae`. That run
stopped at step 4 on a mistake in the fence. After the repair, the same commits went through all
the steps, without a model. Reading the work then found a bug that the tests had missed.

To check that the books still fit together, run `uv run catena.py check --books ..`
from `catena-aurea`. No model runs, and no book is changed.
