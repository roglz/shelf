# Plan: `shelf import FILE`

Import books from a CSV file into the shelf.

## Decisions

- **Input:** a CSV file whose first line is the header `title,author`, read with
  Python's `csv` module so quoted commas such as `"I, Robot"` work.
- **Status:** imported books get the status `to-read`.
- **Duplicates (Option A):** a row whose exact title and author are already on
  the shelf is skipped and reported, not added again. Running the same file
  twice changes nothing.
- **Matching:** title and author are compared exactly (no case-folding or
  whitespace trimming).
- **Repeats inside one file:** once a row is imported, it counts as "on the
  shelf" for the rows after it. `books.csv` repeats *A Wizard of Earthsea* and
  *Piranesi*.

### Options considered for duplicates

| Option | Behavior | Why choose it |
| --- | --- | --- |
| **A. Skip and report** (chosen) | Add only new books, list skipped ones, exit 0 | Safe to re-run; a reading list never needs the same book twice |
| B. Fail the whole import | Report every conflict, exit 1, change nothing | When a duplicate means the CSV itself is wrong |
| C. Add anyway | Every row becomes a book, like `shelf add` | When you really keep several copies or editions |
| D. Flag `--on-duplicate` | Skip by default, configurable | When different files need different rules; more interface to maintain |

## Tasks

### 1. Import new books — done (commit `d2b15c6`)

- [x] Add `shelf import FILE` in `shelf/commands/import_books.py` (picked up
      automatically by `shelf/commands/__init__.py`).
- [x] Require the header `title,author`; accept a byte-order mark and skip
      blank lines.
- [x] Add each row as a `to-read` book with `Store.add_many()`, which saves the
      shelf once.
- [x] Print `Added ...` for each book, then `Imported N books from FILE.`
- [x] Check the whole file before saving: a missing file, wrong header or row
      without both a title and an author is an error (exit 1, naming the line)
      and leaves the shelf unchanged.
- [x] Tests in `tests/test_import.py`.

### 2. Skip duplicates — done

- [x] Skip a row whose exact title and author are already on the shelf, or
      appeared earlier in the same file.
- [x] Print `Skipped (already on shelf): TITLE by AUTHOR` for each skipped row,
      in file order alongside the `Added ...` lines.
- [x] End with `Imported N books from FILE, skipped M.` (the `, skipped M` part
      only when M > 0) and exit 0.
- [x] Tests: a duplicate of a book already on the shelf, a repeat within the
      file, re-importing the same file changes nothing, and `books.csv` imports
      5 books and skips 2.
