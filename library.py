"""
library.py
----------
Core business logic for the Library Management System.

The Library class encapsulates all operations on books, members, and
transactions, and is the single point of interaction with the database
for the rest of the application (CLI, tests, etc.) - a simple example
of separating data access from presentation.
"""

import sqlite3
from datetime import date
from typing import List, Optional

from database import get_connection, initialize_database
from models import Book, Member, Transaction


class LibraryError(Exception):
    """Base exception for library operations."""


class BookNotFoundError(LibraryError):
    pass


class MemberNotFoundError(LibraryError):
    pass


class NoCopiesAvailableError(LibraryError):
    pass


class Library:
    """Encapsulates all Library Management System operations."""

    def __init__(self, db_path: str = None):
        self.conn: sqlite3.Connection = get_connection(db_path)
        initialize_database(self.conn)

    # ------------------------------------------------------------------
    # Book operations: add, update, search
    # ------------------------------------------------------------------
    def add_book(self, title: str, author: str, isbn: str,
                 total_copies: int = 1) -> Book:
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO books (title, author, isbn, total_copies, available_copies)
               VALUES (?, ?, ?, ?, ?)""",
            (title, author, isbn, total_copies, total_copies),
        )
        self.conn.commit()
        return Book(title, author, isbn, total_copies, total_copies, cursor.lastrowid)

    def update_book(self, book_id: int, **fields) -> Book:
        """Update one or more fields of a book: title, author, isbn, total_copies."""
        book = self.get_book(book_id)
        if book is None:
            raise BookNotFoundError(f"No book with id {book_id}")

        allowed = {"title", "author", "isbn", "total_copies"}
        updates = {k: v for k, v in fields.items() if k in allowed}
        if not updates:
            return book

        set_clause = ", ".join(f"{k} = ?" for k in updates)
        values = list(updates.values()) + [book_id]
        self.conn.execute(f"UPDATE books SET {set_clause} WHERE book_id = ?", values)
        self.conn.commit()
        return self.get_book(book_id)

    def get_book(self, book_id: int) -> Optional[Book]:
        row = self.conn.execute(
            "SELECT * FROM books WHERE book_id = ?", (book_id,)
        ).fetchone()
        return self._row_to_book(row) if row else None

    def search_books(self, keyword: str) -> List[Book]:
        """Search by title or author (case-insensitive, partial match)."""
        like = f"%{keyword.lower()}%"
        rows = self.conn.execute(
            """SELECT * FROM books
               WHERE LOWER(title) LIKE ? OR LOWER(author) LIKE ?""",
            (like, like),
        ).fetchall()
        return [self._row_to_book(r) for r in rows]

    def list_books(self) -> List[Book]:
        rows = self.conn.execute("SELECT * FROM books ORDER BY title").fetchall()
        return [self._row_to_book(r) for r in rows]

    # ------------------------------------------------------------------
    # Member operations
    # ------------------------------------------------------------------
    def add_member(self, name: str, email: str) -> Member:
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO members (name, email) VALUES (?, ?)", (name, email)
        )
        self.conn.commit()
        return Member(name, email, cursor.lastrowid)

    def get_member(self, member_id: int) -> Optional[Member]:
        row = self.conn.execute(
            "SELECT * FROM members WHERE member_id = ?", (member_id,)
        ).fetchone()
        return Member(row["name"], row["email"], row["member_id"]) if row else None

    # ------------------------------------------------------------------
    # Issue / Return (transactions)
    # ------------------------------------------------------------------
    def issue_book(self, book_id: int, member_id: int) -> Transaction:
        book = self.get_book(book_id)
        if book is None:
            raise BookNotFoundError(f"No book with id {book_id}")
        if self.get_member(member_id) is None:
            raise MemberNotFoundError(f"No member with id {member_id}")
        if not book.is_available():
            raise NoCopiesAvailableError(f"No copies available for '{book.title}'")

        issue_date = date.today().isoformat()
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO transactions (book_id, member_id, issue_date, return_date)
               VALUES (?, ?, ?, NULL)""",
            (book_id, member_id, issue_date),
        )
        self.conn.execute(
            "UPDATE books SET available_copies = available_copies - 1 WHERE book_id = ?",
            (book_id,),
        )
        self.conn.commit()
        return Transaction(book_id, member_id, issue_date, None, cursor.lastrowid)

    def return_book(self, transaction_id: int) -> Transaction:
        row = self.conn.execute(
            "SELECT * FROM transactions WHERE transaction_id = ?", (transaction_id,)
        ).fetchone()
        if row is None:
            raise LibraryError(f"No transaction with id {transaction_id}")
        if row["return_date"] is not None:
            raise LibraryError(f"Transaction {transaction_id} was already returned")

        return_date = date.today().isoformat()
        self.conn.execute(
            "UPDATE transactions SET return_date = ? WHERE transaction_id = ?",
            (return_date, transaction_id),
        )
        self.conn.execute(
            "UPDATE books SET available_copies = available_copies + 1 WHERE book_id = ?",
            (row["book_id"],),
        )
        self.conn.commit()
        return Transaction(
            row["book_id"], row["member_id"], row["issue_date"],
            return_date, transaction_id,
        )

    def active_loans_for_member(self, member_id: int) -> List[Transaction]:
        rows = self.conn.execute(
            """SELECT * FROM transactions
               WHERE member_id = ? AND return_date IS NULL""",
            (member_id,),
        ).fetchall()
        return [
            Transaction(r["book_id"], r["member_id"], r["issue_date"],
                        r["return_date"], r["transaction_id"])
            for r in rows
        ]

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _row_to_book(row: sqlite3.Row) -> Book:
        return Book(
            title=row["title"],
            author=row["author"],
            isbn=row["isbn"],
            total_copies=row["total_copies"],
            available_copies=row["available_copies"],
            book_id=row["book_id"],
        )

    def close(self):
        self.conn.close()
