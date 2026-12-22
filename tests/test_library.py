import json
import tempfile
import unittest
from pathlib import Path

from library import BookLibrary, load_sample_books


class BookLibraryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_path = Path(self.temp_dir.name) / "nested" / "books.json"
        self.library = BookLibrary(self.data_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_and_persist_book(self):
        book = self.library.add_book("Dune", "Frank Herbert", "Science Fiction")
        self.assertEqual(book["id"], 1)
        loaded = BookLibrary(self.data_path)
        self.assertEqual(loaded.get_book(1)["title"], "Dune")

    def test_add_trims_fields_and_increments_ids(self):
        first = self.library.add_book("  Dune ", " Frank Herbert ", " Sci-Fi ")
        second = self.library.add_book("Foundation", "Isaac Asimov", "Sci-Fi")
        self.assertEqual(first["title"], "Dune")
        self.assertEqual(second["id"], 2)

    def test_rejects_empty_fields(self):
        with self.assertRaises(ValueError):
            self.library.add_book("  ", "Author", "Genre")

    def test_rejects_invalid_status(self):
        with self.assertRaises(ValueError):
            self.library.add_book("Dune", "Frank Herbert", "Sci-Fi", "abandoned")

    def test_edit_book(self):
        self.library.add_book("Dune", "Frank Herbert", "Sci-Fi")
        updated = self.library.edit_book(1, title="Dune Messiah", status="reading")
        self.assertEqual(updated["title"], "Dune Messiah")
        self.assertEqual(updated["status"], "reading")

    def test_edit_missing_book_raises(self):
        with self.assertRaises(KeyError):
            self.library.edit_book(99, title="Unknown")

    def test_remove_book(self):
        self.library.add_book("Dune", "Frank Herbert", "Sci-Fi")
        removed = self.library.remove_book(1)
        self.assertEqual(removed["title"], "Dune")
        self.assertEqual(self.library.list_books(), [])

    def test_search_is_case_insensitive_across_fields(self):
        self.library.add_book("Dune", "Frank Herbert", "Science Fiction")
        self.assertEqual(len(self.library.search_books("FRANK")), 1)
        self.assertEqual(len(self.library.search_books("fiction")), 1)

    def test_search_rejects_blank_query(self):
        with self.assertRaises(ValueError):
            self.library.search_books("  ")

    def test_filter_by_status_and_genre(self):
        self.library.add_book("Dune", "Frank Herbert", "Sci-Fi", "reading")
        self.library.add_book("Emma", "Jane Austen", "Classic", "finished")
        self.assertEqual(len(self.library.list_books(status="reading")), 1)
        self.assertEqual(len(self.library.list_books(genre="classic")), 1)

    def test_list_is_sorted_without_mutating_storage_order(self):
        self.library.add_book("Zulu", "A", "Fiction")
        self.library.add_book("Alpha", "B", "Fiction")
        self.assertEqual([b["title"] for b in self.library.list_books()], ["Alpha", "Zulu"])
        self.assertEqual([b["title"] for b in self.library.books], ["Zulu", "Alpha"])

    def test_missing_file_starts_empty(self):
        self.assertEqual(self.library.list_books(), [])

    def test_invalid_json_is_reported(self):
        self.data_path.parent.mkdir(parents=True, exist_ok=True)
        self.data_path.write_text("not json", encoding="utf-8")
        with self.assertRaises(ValueError):
            BookLibrary(self.data_path)

    def test_sample_loader_does_not_overwrite_existing_data(self):
        sample = Path(self.temp_dir.name) / "samples.json"
        sample.write_text(json.dumps([{"id": 1, "title": "Sample"}]), encoding="utf-8")
        self.data_path.parent.mkdir(parents=True, exist_ok=True)
        self.data_path.write_text("[]", encoding="utf-8")
        self.assertFalse(load_sample_books(sample, self.data_path))
        self.assertEqual(self.data_path.read_text(encoding="utf-8"), "[]")

    def test_sample_loader_creates_data_file(self):
        sample = Path(self.temp_dir.name) / "samples.json"
        sample.write_text("[]", encoding="utf-8")
        self.assertTrue(load_sample_books(sample, self.data_path))
        self.assertEqual(json.loads(self.data_path.read_text(encoding="utf-8")), [])


if __name__ == "__main__":
    unittest.main()
