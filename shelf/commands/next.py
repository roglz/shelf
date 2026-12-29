"""shelf next"""

from __future__ import annotations

import argparse
from datetime import datetime

from shelf.store import Store

PRIORITY = {"reading": 0, "to-read": 1}


def register(subparsers) -> None:
    parser = subparsers.add_parser("next", help="suggest a book to read next")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    books = store.load()
    if not books:
        print("Your shelf is empty. Add a book with: shelf add TITLE AUTHOR")
        return 0

    recommendation = min(
        (book for book in books if book.status in PRIORITY),
        key=lambda book: (PRIORITY[book.status], datetime.fromisoformat(book.added_at), -book.id),
        default=None,
    )
    if recommendation is None:
        print("No books left to read.")
    else:
        print(recommendation)
    return 0
