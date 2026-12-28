import json

from tests.support import ShelfTestCase


class ImportCommandTest(ShelfTestCase):
    def write_csv(self, text: str, name: str = "books.csv"):
        path = self.home / name
        path.write_text(text, encoding="utf-8")
        return path

    def shelf_titles(self):
        if not self.shelf_path.exists():
            return []
        return [book["title"] for book in json.loads(self.shelf_path.read_text(encoding="utf-8"))]

    def test_import_adds_each_row_as_a_to_read_book(self):
        path = self.write_csv(
            "title,author\n"
            "Piranesi,Susanna Clarke\n"
            '"I, Robot",Isaac Asimov\n'
        )

        result = self.shelf("import", str(path))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "Added #1 [to-read] Piranesi by Susanna Clarke",
            "Added #2 [to-read] I, Robot by Isaac Asimov",
            "Imported 2 books from books.csv.",
        ])

    def test_imported_books_follow_existing_ids(self):
        self.shelf("add", "Dune", "Frank Herbert", "--status", "reading")
        path = self.write_csv("title,author\nThe Fifth Season,N. K. Jemisin\n")

        self.shelf("import", str(path))
        result = self.shelf("list")

        self.assertEqual(result.stdout.splitlines(), [
            "#1 [reading] Dune by Frank Herbert",
            "#2 [to-read] The Fifth Season by N. K. Jemisin",
        ])

    def test_a_byte_order_mark_and_blank_lines_are_accepted(self):
        path = self.home / "excel.csv"
        path.write_text("\ufefftitle,author\n\nPiranesi,Susanna Clarke\n", encoding="utf-8")

        result = self.shelf("import", str(path))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.shelf_titles(), ["Piranesi"])

    def test_a_header_only_file_imports_nothing(self):
        path = self.write_csv("title,author\n")

        result = self.shelf("import", str(path))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Imported 0 books from books.csv.\n")

    def test_a_missing_file_is_an_error(self):
        result = self.shelf("import", str(self.home / "nope.csv"))

        self.assertEqual(result.returncode, 1)
        self.assertIn("no such file", result.stderr)
        self.assertFalse(self.shelf_path.exists())

    def test_a_wrong_header_is_an_error_and_changes_nothing(self):
        path = self.write_csv("name,writer\nPiranesi,Susanna Clarke\n")

        result = self.shelf("import", str(path))

        self.assertEqual(result.returncode, 1)
        self.assertIn("title,author", result.stderr)
        self.assertEqual(self.shelf_titles(), [])

    def test_a_bad_row_names_its_line_and_changes_nothing(self):
        self.shelf("add", "Dune", "Frank Herbert")
        path = self.write_csv("title,author\nPiranesi,Susanna Clarke\nNo Author\n")

        result = self.shelf("import", str(path))

        self.assertEqual(result.returncode, 1)
        self.assertIn("line 3", result.stderr)
        self.assertEqual(self.shelf_titles(), ["Dune"])
