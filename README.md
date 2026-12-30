# Bibliotheca

A collection of separate projects, called books. This repository holds only the
index and the shared instructions. Each book lives in its own repository.

- [INDEX.md](INDEX.md): what each book is for, and whether it is open
- [AGENTS.md](AGENTS.md): the rules for working in the collection

## Repositories

- [arcanum-artifex](https://github.com/MarieLynneBlock/arcanum-artifex)
- [bestiarium-artificis](https://github.com/MarieLynneBlock/bestiarium-artificis)
- [catena-aurea](https://github.com/MarieLynneBlock/catena-aurea)
- [clavis-sigillata](https://github.com/MarieLynneBlock/clavis-sigillata)
- [familiaris](https://github.com/MarieLynneBlock/familiaris)
- [grammatica-arcana](https://github.com/MarieLynneBlock/grammatica-arcana)
- [homunculus](https://github.com/MarieLynneBlock/homunculus)
- [liber-paenitentialis](https://github.com/MarieLynneBlock/liber-paenitentialis)
- [malleus-daemonum](https://github.com/MarieLynneBlock/malleus-daemonum)
- [probatio-diabolica](https://github.com/MarieLynneBlock/probatio-diabolica)

Run `./sync.sh` to clone every book listed above into this folder, or to update
the ones already here. Git ignores book folders here.

What the tools produce is not in any repository. Logs, runs, letters and confessions
go to `~/.bibliotheca`, one folder for each book, so a new clone loses nothing. To have
them on another computer too, keep that folder in a private repository or in a synced
folder. `sync.sh` does not touch it.

To let an agent work on one book without supervision, run
`LOOSE_TOKEN=... ./loose.sh <book> <command>`. It gives the command a fresh clone of that
book and an empty home folder, and keeps it out of this workspace, `~/.bibliotheca` and
the keys in the home folder. The token should reach that one repository only. macOS only.

To check that the books still fit together, run `uv run catena.py check --books ..`
from `catena-aurea`. No model runs, and no book is changed.
