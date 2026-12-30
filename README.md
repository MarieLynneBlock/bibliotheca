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
- [homunculus](https://github.com/MarieLynneBlock/homunculus)
- [liber-paenitentialis](https://github.com/MarieLynneBlock/liber-paenitentialis)
- [malleus-daemonum](https://github.com/MarieLynneBlock/malleus-daemonum)
- [probatio-diabolica](https://github.com/MarieLynneBlock/probatio-diabolica)

Run `./sync.sh` to clone every book listed above into this folder, or to update
the ones already here. Git ignores book folders here.

To check that the books still fit together, run `uv run catena.py check --books ..`
from `catena-aurea`. No model runs, and no book is changed.
