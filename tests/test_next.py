import json
import os

from shelf.models import Book
from tests.support import ShelfTestCase

EARLIER = "2026-05-11T19:40:26+00:00"
LATER = "2026-05-11T19:40:27+00:00"
EMPTY_SHELF_MESSAGE = "Your shelf is empty. Add a book with: shelf add TITLE AUTHOR"


class NextCommandTest(ShelfTestCase):
    def write_books(self, *books: Book) -> None:
        data = json.dumps([book.to_dict() for book in books])
        self.shelf_path.write_text(data, encoding="utf-8")

    def assert_next(self, expected: str) -> None:
        result = self.shelf("next")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, expected + "\n")
        self.assertEqual(result.stderr, "")

    def assert_next_leaves_file_unchanged(self, expected: str) -> None:
        # Backdate the file so even an immediate rewrite of identical bytes is visible.
        os.utime(self.shelf_path, (0, 0))
        before = self.shelf_path.read_bytes()
        modified = self.shelf_path.stat().st_mtime_ns

        self.assert_next(expected)

        self.assertEqual(self.shelf_path.read_bytes(), before)
        self.assertEqual(self.shelf_path.stat().st_mtime_ns, modified)

    def test_reading_takes_priority_over_to_read(self):
        self.write_books(
            Book(1, "Dune", "Frank Herbert", added_at=EARLIER),
            Book(2, "Kindred", "Octavia E. Butler", "reading", added_at=LATER),
        )
        self.assert_next("#2 [reading] Kindred by Octavia E. Butler")

    def test_oldest_reading_book_is_selected(self):
        self.write_books(
            Book(3, "Dune", "Frank Herbert", "reading", added_at=LATER),
            Book(2, "Kindred", "Octavia E. Butler", "reading", added_at=EARLIER),
            Book(1, "Piranesi", "Susanna Clarke", "reading", added_at=LATER),
        )
        self.assert_next("#2 [reading] Kindred by Octavia E. Butler")

    def test_oldest_to_read_book_is_selected(self):
        self.write_books(
            Book(1, "Dune", "Frank Herbert", added_at=LATER),
            Book(2, "Piranesi", "Susanna Clarke", added_at=EARLIER),
            Book(3, "Kindred", "Octavia E. Butler", added_at=LATER),
        )
        self.assert_next("#2 [to-read] Piranesi by Susanna Clarke")

    def test_highest_id_breaks_timestamp_ties_regardless_of_storage_order(self):
        for status in ("reading", "to-read"):
            self.write_books(
                Book(9, "Dune", "Frank Herbert", status, added_at=EARLIER),
                Book(10, "Piranesi", "Susanna Clarke", status, added_at=EARLIER),
                Book(8, "Kindred", "Octavia E. Butler", status, added_at=EARLIER),
            )
            self.assert_next(f"#10 [{status}] Piranesi by Susanna Clarke")

    def test_duplicate_entries_are_independent(self):
        self.write_books(
            Book(1, "Dune", "Frank Herbert", "done", added_at=EARLIER, finished_at=LATER),
            Book(2, "Dune", "Frank Herbert", added_at=EARLIER),
            Book(3, "Dune", "Frank Herbert", added_at=LATER),
        )
        self.assert_next("#2 [to-read] Dune by Frank Herbert")

    def test_done_books_are_excluded(self):
        self.write_books(
            Book(1, "Dune", "Frank Herbert", "done", added_at=EARLIER, finished_at=LATER),
            Book(2, "Piranesi", "Susanna Clarke", added_at=LATER),
        )
        self.assert_next("#2 [to-read] Piranesi by Susanna Clarke")

    def test_missing_shelf_shows_empty_message_without_creating_file(self):
        self.assert_next(EMPTY_SHELF_MESSAGE)
        self.assertFalse(self.shelf_path.exists())

    def test_empty_list_shows_empty_message_without_rewriting_file(self):
        self.write_books()
        self.assert_next_leaves_file_unchanged(EMPTY_SHELF_MESSAGE)

    def test_fully_read_shelf_returns_success_with_distinct_message(self):
        self.write_books(
            Book(1, "Dune", "Frank Herbert", "done", added_at=EARLIER, finished_at=LATER),
        )
        self.assert_next_leaves_file_unchanged("No books left to read.")

    def test_next_does_not_modify_storage(self):
        self.write_books(Book(1, "Dune", "Frank Herbert", added_at=EARLIER))
        self.assert_next_leaves_file_unchanged("#1 [to-read] Dune by Frank Herbert")
