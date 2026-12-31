---
name: publish-book
description: Give a finished first version of a book its own GitHub repository, link it from the root, join it to Catena's check and lock its main. Also finds what is still missing for books that are already on GitHub. Use when asked to publish, push or release a new book, when given the URL of its new remote, or to check whether the set-up of a book is complete.
---

# Publish a book

Work from the bibliotheca root. This happens on GitHub, in public, in several repositories,
and the order matters: each step needs the one before it.

Show the user the steps that apply, with the name, the description and the text of the
first commit, and ask once for all of them. A yes to these steps is not a yes to a merge:
the user merges.

`python3 .github/book.py check --github <book>` says at any moment what is still missing.
Start there when a book is already on GitHub, and do only what it names.

## 1. Look before the first commit

Read `.github/instructions/commits.instructions.md`, and the book's own part of it. Then,
in the folder of the book:

- Run its check. It must pass.
- Look for what must not be public: keys, `.env`, paths such as `/Users/`, e-mail
  addresses, logs and runs. Look at the list of files, not only at a search.
- `git config user.name` and `user.email` must be the user's own. No AI tool as author or
  co-author: the attribution check refuses it.

## 2. The first commit and the repository

```sh
git init -q -b main
git rev-parse --show-toplevel      # must print the folder of the book, not the root
git add -A && git status --short   # read this list before you commit
git commit -m "feature(<scope>): <what the first version does>"
```

- The first commit describes what the book does. No "initial commit".
- If the user made the remote, check that it is empty and that its **name is the same as
  the folder**. A typo there breaks `sync.sh` and Catena's check, and is easy to fix now.
- If not, make it. The description is one to three plain sentences on what it does, for
  somebody who has never seen the bibliotheca, and may end with the tagline and an emoji:

```sh
gh repo create MarieLynneBlock/<book> --public --source . --remote origin --push \
  --description "<description>"
```

This first push is the only one that goes to `main` directly.

## 3. The root

On a branch in the root, one pull request with both:

- The row of the book under Open in `INDEX.md`, if it is not on `main` yet.
- Its link in the list of `README.md`, in alphabetical order.

Together, because Catena fails for a link to a book that the index does not list as open.

## 4. Catena, for a tool of the loop only

Skip this for a book that no other book reads from or writes for.

1. In `catena-aurea`, on a branch: the step in `catena.py`, the book in `BOOKS` in
   `.github/pairs.py`, and its checkout in `.github/workflows/joins.yml`. Ask first,
   because it is another book.
2. When that is merged, on a branch in the new book: `.github/workflows/joins.yml`, copied
   unchanged from a sibling that has one, such as `clavis-sigillata`. Before the merge in
   Catena, this check would pass without looking at the new book.

A pull request that needs another one says so with a line `Joins: <book>#<number>`.

## 5. The lock

Last, because a lock that asks for a check that is not on `main` blocks every pull request,
and one made too early never asks for the joins check at all.

Look on GitHub first: every pull request above must be merged.

```sh
python3 .github/book.py lock <book>            # shows what it would do
python3 .github/book.py lock <book> --write    # after a yes
```

It copies the lock of the root and asks for the checks that the book has on `main`. Run it
again whenever a workflow is added.

## 6. Finish

`python3 .github/book.py check --github <book>` must pass, apart from the banner if there is
none yet. Then give the user the links to the open pull requests, with the order to merge
them in, and what is left.

- GitHub can take a minute to show a merge. Look again before you say that it failed.
- A shelf in the user's profile README shows the books too. That is another repository:
  mention it, and leave it alone unless asked.
