"""Core logic for a small JSON-backed digital book library."""

import json
from pathlib import Path


class BookLibrary:
    """Manage books stored in a JSON file."""

    VALID_STATUSES = {"to-read", "reading", "finished"}

    def __init__(self, storage_path):
        self.storage_path = Path(storage_path)
        self.books = []
        self.load()

    def load(self):
        """Load books from disk, or start with an empty collection."""
        if not self.storage_path.exists():
            self.books = []
            return
        try:
            data = json.loads(self.storage_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            raise ValueError(f"Could not read library data: {exc}") from exc
        if not isinstance(data, list):
            raise ValueError("Library data must be a JSON list.")
        self.books = data
        self._validate_loaded_books()

    def save(self):
        """Persist the current collection as readable JSON."""
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.storage_path.write_text(
            json.dumps(self.books, ensure_ascii=False, indent=4) + "\n",
            encoding="utf-8",
        )

    def _validate_loaded_books(self):
        seen_ids = set()
        for book in self.books:
            if not isinstance(book, dict):
                raise ValueError("Each book record must be an object.")
            required = {"id", "title", "author", "genre", "status"}
            if not required.issubset(book):
                raise ValueError("A book record is missing required fields.")
            if book["id"] in seen_ids:
                raise ValueError("Book IDs must be unique.")
            seen_ids.add(book["id"])
            if book["status"] not in self.VALID_STATUSES:
                raise ValueError(f"Invalid reading status: {book['status']}")

    @staticmethod
    def _clean_text(value, field_name):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} cannot be empty.")
        return value.strip()

    def add_book(self, title, author, genre, status="to-read"):
        title = self._clean_text(title, "Title")
        author = self._clean_text(author, "Author")
        genre = self._clean_text(genre, "Genre")
        if status not in self.VALID_STATUSES:
            raise ValueError("Status must be to-read, reading, or finished.")
        next_id = max((book["id"] for book in self.books), default=0) + 1
        book = {"id": next_id, "title": title, "author": author,
                "genre": genre, "status": status}
        self.books.append(book)
        self.save()
        return book

    def edit_book(self, book_id, title=None, author=None, genre=None, status=None):
        book = self.get_book(book_id)
        updates = {"title": title, "author": author, "genre": genre, "status": status}
        for field, value in updates.items():
            if value is not None:
                if field == "status":
                    if value not in self.VALID_STATUSES:
                        raise ValueError("Status must be to-read, reading, or finished.")
                else:
                    value = self._clean_text(value, field.capitalize())
                book[field] = value
        self.save()
        return book

    def remove_book(self, book_id):
        book = self.get_book(book_id)
        self.books.remove(book)
        self.save()
        return book

    def get_book(self, book_id):
        for book in self.books:
            if book["id"] == book_id:
                return book
        raise KeyError(f"No book found with ID {book_id}.")

    def list_books(self, status=None, genre=None):
        result = self.books[:]
        if status is not None:
            if status not in self.VALID_STATUSES:
                raise ValueError("Unknown reading status.")
            result = [book for book in result if book["status"] == status]
        if genre is not None:
            result = [book for book in result if book["genre"].casefold() == genre.casefold()]
        return sorted(result, key=lambda book: book["title"].casefold())

    def search_books(self, query):
        query = self._clean_text(query, "Search query").casefold()
        return [book for book in self.books
                if query in book["title"].casefold()
                or query in book["author"].casefold()
                or query in book["genre"].casefold()]


def load_sample_books(sample_path, storage_path):
    """Copy sample records into storage only when no library file exists."""
    storage_path = Path(storage_path)
    if storage_path.exists():
        return False
    data = json.loads(Path(sample_path).read_text(encoding="utf-8"))
    storage_path.parent.mkdir(parents=True, exist_ok=True)
    storage_path.write_text(json.dumps(data, ensure_ascii=False, indent=4) + "\n", encoding="utf-8")
    return True
