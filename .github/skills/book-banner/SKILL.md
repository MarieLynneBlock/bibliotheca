---
name: book-banner
description: Make or change the animated banner of a book in the bibliotheca, so that it belongs with its siblings without repeating one. Use when a book needs a banner, emblem, logo, colours or animation, or when the user does not like the one it has.
---

# Book banner

A banner is an SVG of 1600 x 400 with its animation inside it, and a still PNG. Name,
meaning and tagline are in the row of the book in `INDEX.md`: use them as they are, with
the joke word that the row marks.

The user judges this by eye, and most banners took several rounds. So show choices early,
side by side, and change one thing at a time.

The commands below use `B=.github/skills/book-banner/scripts/banner.py`, from the
bibliotheca root. Work in a scratch folder outside the books until the user is happy.

## 1. Look first

- `python3 $B family` lists the base and accent of every banner there is. It reads the
  banners themselves, so it is never out of date.
- Look at the `banner.png` of every sibling, not only at the list.
- Read the README of the book. The emblem shows what this book **does**, not what its name
  means in general.
- The profile README of the user may already have a spine for this book, with a colour or a
  symbol. Ask, or look if you can: a design that is there comes first.

## 2. The family

| Part | What they share | What must differ |
|---|---|---|
| Base | Very dark, two stops, from light at the emblem to dark | The hue |
| Accent | One, bright enough to read | At least 25 degrees of hue from the nearest sibling, or clearly another tone |
| Ring | A thin circle, like a compass or an astrolabe, around the emblem at 200,200 | Its marks, its breaks, what it is made of: a chain, beads, ogham, an arrow |
| Emblem | One symbol in thin lines, with small details in the accent | The symbol |
| Pattern | One motif from the book, repeated at about 5% opacity | The motif |
| Letters | Baskerville, the second word in italics and the accent. The tagline in Courier New, the joke word in the accent | |

What the user turned down before, so do not offer it again:

- Anything like a cartoon, or cute. Figures of people. Blocky or thick shapes.
- A plain ring with the same four points as another book, and simple stripes behind it.
- Text or random signs in the ring that mean nothing for the book.
- Neon colours, and an accent that competes with the base.
- An emblem that touches the ring by accident. Breaking it on purpose is welcome.
- A symbol that can be read as something else. Look at it small, and ask yourself what a
  stranger sees.
- Borrowing the colours of the other books inside one banner.

What they liked: manuscripts, alchemy, sigils, instruments, moons, plants. A ring that is
open somewhere. Two symbols that become one, such as scales with horns.

## 3. Draw

1. Offer three emblems as pictures on one sheet, each with one line on why it fits, and
   recommend one. For colours, offer four to six on the same drawing.
2. Get the letters as paths, in the place where the siblings have them. `|` marks the parts:

   ```sh
   uv run --no-project --with fonttools python $B letters <text> <accent> <muted> \
     "Acta |Agentium" "It is |written|."
   ```

   A name of one word is split too: `"Famili|aris"`. A joke word at the start gets an empty
   part before it: `"|Forgiven|, not forgotten."`
3. Give the background gradient `id="g"`, and put the letters last: `check` and `family`
   read them there.
4. Start the file with `role="img" aria-label="<Name>. <Tagline>"`.

## 4. Animate

- The loop shows what the book does, in 12 to 16 seconds, and begins and ends on the still
  version.
- CSS in the SVG, no script. One or two things move. Slow, with rests.
- `@media (prefers-reduced-motion:reduce){*{animation:none!important}}` is always in it.

## 5. Look, then check

```sh
python3 $B shots <banner.svg> <sheet.png> 0 2 4 6 8 10 12
python3 $B check <banner.svg>
```

Open the sheet and look at it: the still version, the width of a README, and moments of the
loop. Nothing is cut off, nothing overlaps, and the emblem can be recognised at 800 pixels.
Then look at it beside the siblings. `check` finds what a machine can find, and no more.

## 6. Put it in the book

After a yes:

1. Copy it to `<book>/.github/assets/banner.svg`, and make the PNG with
   `python3 $B png <book>/.github/assets/banner.svg`.
2. Line 1 of the README becomes `# ![<Name>. <Tagline>](.github/assets/banner.svg)`.
3. Run `check` again: in a book, it looks at that line and at the PNG too.

A banner is a branch and a pull request of its own: `docs/animated-banner`, with
`docs(readme): add animated banner`. Say in it that the moving version was not seen on
GitHub itself, unless it was.

The user's own `grimoire-repo` skill has a table of the family, for other repositories. Give
them the new row for it: name, what it holds, base, accent, tagline.
