"""Command-line interface for the Digital Book Library."""

import argparse
from pathlib import Path

from library import BookLibrary, load_sample_books

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATA = BASE_DIR / "books.json"
SAMPLE_DATA = BASE_DIR / "sample_books.json"


def display_books(books):
    if not books:
        print("No books found.")
        return
    print(f"{'ID':<4} {'TITLE':<30} {'AUTHOR':<22} {'GENRE':<16} STATUS")
    print("-" * 88)
    for book in books:
        print(f"{book['id']:<4} {book['title'][:29]:<30} {book['author'][:21]:<22} "
              f"{book['genre'][:15]:<16} {book['status']}")


def prompt_required(label):
    while True:
        value = input(f"{label}: ").strip()
        if value:
            return value
        print(f"{label} is required.")


def main():
    parser = argparse.ArgumentParser(description="Manage a personal digital book library.")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA,
                        help="Path to the JSON file used for persistent storage.")
    parser.add_argument("--load-samples", action="store_true",
                        help="Copy sample books into the data file if it does not exist.")
    args = parser.parse_args()

    if args.load_samples:
        created = load_sample_books(SAMPLE_DATA, args.data)
        print("Sample books loaded." if created else "Data file already exists; nothing changed.")

    library = BookLibrary(args.data)
    while True:
        print("\nDIGITAL BOOK LIBRARY")
        print("1. List books  2. Add book  3. Edit book  4. Remove book")
        print("5. Search books  6. Filter books  0. Exit")
        try:
            choice = input("Choose an option: ").strip()
        except EOFError:
            print("\nInput closed. Your library is saved. Goodbye!")
            break
        try:
            if choice == "1":
                display_books(library.list_books())
            elif choice == "2":
                status = input("Status (to-read/reading/finished) [to-read]: ").strip() or "to-read"
                book = library.add_book(prompt_required("Title"), prompt_required("Author"),
                                        prompt_required("Genre"), status)
                print(f"Added '{book['title']}' with ID {book['id']}.")
            elif choice == "3":
                book_id = int(input("Book ID: "))
                current = library.get_book(book_id)
                print("Press Enter to keep the current value.")
                title = input(f"Title [{current['title']}]: ").strip() or None
                author = input(f"Author [{current['author']}]: ").strip() or None
                genre = input(f"Genre [{current['genre']}]: ").strip() or None
                status = input(f"Status [{current['status']}]: ").strip() or None
                library.edit_book(book_id, title, author, genre, status)
                print("Book updated.")
            elif choice == "4":
                book_id = int(input("Book ID to remove: "))
                removed = library.get_book(book_id)
                confirm = input(f"Remove '{removed['title']}'? (y/N): ").strip().casefold()
                if confirm == "y":
                    library.remove_book(book_id)
                    print("Book removed.")
                else:
                    print("Removal cancelled.")
            elif choice == "5":
                display_books(library.search_books(prompt_required("Search title, author, or genre")))
            elif choice == "6":
                status = input("Status (blank for any): ").strip() or None
                genre = input("Genre (blank for any): ").strip() or None
                display_books(library.list_books(status, genre))
            elif choice == "0":
                print("Your library is saved. Goodbye!")
                break
            else:
                print("Please choose one of the listed options.")
        except (ValueError, KeyError) as exc:
            print(f"Error: {exc}")


if __name__ == "__main__":
    main()
