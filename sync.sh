#!/bin/sh
# Clone the books linked in README.md, or update the ones already here.
# Never merges: a book that has diverged is reported and left as it is.
cd "$(dirname "$0")" || exit 1

failed=""
for url in $(grep -o 'https://github.com/MarieLynneBlock/[A-Za-z0-9._-]*' README.md | sort -u); do
  book=$(basename "$url")
  echo "== $book"
  if [ -e "$book/.git" ]; then
    git -C "$book" pull --ff-only || failed="$failed $book"
  else
    git clone "$url" "$book" || failed="$failed $book"
  fi
done

if [ -n "$failed" ]; then
  echo "Not synced:$failed" >&2
  exit 1
fi
