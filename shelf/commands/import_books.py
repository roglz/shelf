"""shelf import FILE

FILE is a CSV file whose first line is the header ``title,author``. Every row
becomes a to-read book. The file is checked completely before anything is
saved, so a bad file leaves the shelf unchanged.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from shelf.store import ShelfError, Store

HEADER = ["title", "author"]


def register(subparsers) -> None:
    parser = subparsers.add_parser("import", help="add books from a CSV file")
    parser.add_argument("file", help="a CSV file with the header: title,author")
    parser.set_defaults(handler=run)


def read_books(path: Path) -> list[tuple[str, str]]:
    """Return the (title, author) rows of a CSV file, or raise ShelfError."""
    try:
        # utf-8-sig also accepts the byte order mark that spreadsheet apps add.
        with path.open(encoding="utf-8-sig", newline="") as file:
            rows = list(csv.reader(file))
    except FileNotFoundError:
        raise ShelfError(f"no such file: {path}") from None
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise ShelfError(f"cannot read {path}: {error}") from None

    if not rows or rows[0] != HEADER:
        raise ShelfError(f"{path}: the first line must be the header: {','.join(HEADER)}")

    entries = []
    for line_number, row in enumerate(rows[1:], start=2):
        if not row:
            continue  # ignore blank lines
        if len(row) != 2 or not row[0] or not row[1]:
            raise ShelfError(f"{path}, line {line_number}: expected a title and an author")
        entries.append((row[0], row[1]))
    return entries


def run(args: argparse.Namespace, store: Store) -> int:
    path = Path(args.file)
    entries = read_books(path)

    # A row is a duplicate if its exact title and author are already on the
    # shelf or appeared earlier in this file.
    seen = {(book.title, book.author) for book in store.load()}
    new_entries = []
    is_new = []
    for entry in entries:
        is_new.append(entry not in seen)
        if entry not in seen:
            seen.add(entry)
            new_entries.append(entry)

    # Save once, then report every row in file order.
    added = iter(store.add_many(new_entries) if new_entries else [])
    for (title, author), new in zip(entries, is_new):
        if new:
            print(f"Added {next(added)}")
        else:
            print(f"Skipped (already on shelf): {title} by {author}")

    imported = len(new_entries)
    skipped = len(entries) - imported
    noun = "book" if imported == 1 else "books"
    summary = f"Imported {imported} {noun} from {path.name}"
    if skipped:
        summary += f", skipped {skipped}"
    print(summary + ".")
    return 0
