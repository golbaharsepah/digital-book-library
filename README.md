# Digital Book Library

A small command-line book-library manager built with Python's standard library. It stores records in JSON so your collection is still available after the program closes.

## Features
- Add, edit, and remove books (removal asks for confirmation).
- List all books or filter by reading status and genre.
- Search titles, authors, and genres without case sensitivity.
- Track each book as `to-read`, `reading`, or `finished`.
- Persistent JSON storage and optional sample records.
- Input validation and helpful error messages.

## Requirements
- Python 3.8 or newer
- No third-party packages

## Run
```bash
python main.py
```
The first run creates `books.json` when you add a book. To start with the included examples:
```bash
python main.py --load-samples
```
Sample records are copied only if the selected data file does not already exist. To use another storage location:
```bash
python main.py --data path/to/my_books.json
```

## Use
Choose an option from the menu. Each book has a numeric ID, title, author, genre, and reading status. When editing, press Enter to keep an existing value. Search checks title, author, and genre. Filters can be combined; leave either prompt blank to ignore that filter.

Example record:
```json
{
    "id": 1,
    "title": "The Hobbit",
    "author": "J.R.R. Tolkien",
    "genre": "Fantasy",
    "status": "finished"
}
```

## Project structure
```text
.
├── library.py
├── main.py
├── sample_books.json
├── tests/
│   └── test_library.py
├── .gitignore
└── README.md
```

## Tests
Run with:
```bash
python -m unittest discover -s tests -v
```
Tests cover adding, editing, removing, persistence, validation, search, filtering, sorting, missing/corrupt data, and safe sample loading.

## Limitations and future improvements
- This is a local, single-user command-line application; it does not sync across devices.
- JSON is suitable for a small personal collection, but a database would be more appropriate for larger collections or concurrent users.
- Future improvements could include due dates, ratings, export to CSV, and a graphical interface.
