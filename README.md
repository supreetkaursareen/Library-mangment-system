# Library Management System

A simple Library Management System built with **Python**, **SQL (SQLite)**, and
**Object-Oriented Programming**.

## Features
- Add, update, and search books (by title or author)
- Add members
- Issue and return books, with automatic tracking of available copies
- View a member's active loans
- Relational database design: `books`, `members`, and `transactions` tables
  (transactions link books and members and record issue/return dates)

## Project Structure
```
library_management_system/
├── database.py      # SQLite connection + schema creation
├── models.py        # OOP domain models: Book, Member, Transaction
├── library.py        # Core business logic (Library service class)
├── cli.py           # Command-line interface to interact with the system
├── tests/
│   └── test_library.py   # Unit tests (12 tests, covers core + edge cases)
└── README.md
```

## How to Run

Requires Python 3.8+. No external dependencies (uses the built-in `sqlite3` module).

**Run the app:**
```bash
python cli.py
```

**Run the tests:**
```bash
python -m unittest discover -s tests -v
```

## Design Notes
- **OOP**: `Book`, `Member`, and `Transaction` are modeled as dataclasses;
  `Library` is a service class encapsulating all data operations, keeping
  data models separate from data access logic.
- **Database design**: a normalized relational schema — `books` and `members`
  are independent entities, and `transactions` is a linking table that
  records each issue/return event with foreign keys to both.
- **Error handling**: custom exceptions (`BookNotFoundError`,
  `MemberNotFoundError`, `NoCopiesAvailableError`) make failure cases explicit
  and testable instead of relying on generic exceptions.
- **Testing**: unit tests use an in-memory SQLite database (`:memory:`) so
  they run fast and don't touch the real `library.db` file.
