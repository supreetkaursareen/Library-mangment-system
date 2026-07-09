"""
test_library.py
----------------
Unit tests for the Library Management System.
Run with: python -m unittest discover -s tests -v   (from project root)
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from library import (
    Library, BookNotFoundError, MemberNotFoundError, NoCopiesAvailableError, LibraryError,
)


class TestLibraryManagementSystem(unittest.TestCase):

    def setUp(self):
        # Use an in-memory database so each test starts clean and fast.
        self.library = Library(db_path=":memory:")

    def tearDown(self):
        self.library.close()

    def test_add_book(self):
        book = self.library.add_book("Clean Code", "Robert C. Martin", "111", 2)
        self.assertIsNotNone(book.book_id)
        self.assertEqual(book.available_copies, 2)

    def test_update_book(self):
        book = self.library.add_book("Refactoring", "Martin Fowler", "222", 1)
        updated = self.library.update_book(book.book_id, title="Refactoring 2nd Ed")
        self.assertEqual(updated.title, "Refactoring 2nd Ed")

    def test_update_nonexistent_book_raises(self):
        with self.assertRaises(BookNotFoundError):
            self.library.update_book(999, title="Nope")

    def test_search_books_by_title_and_author(self):
        self.library.add_book("The Pragmatic Programmer", "Andrew Hunt", "333")
        self.library.add_book("Python Crash Course", "Eric Matthes", "444")

        by_title = self.library.search_books("pragmatic")
        by_author = self.library.search_books("matthes")

        self.assertEqual(len(by_title), 1)
        self.assertEqual(len(by_author), 1)
        self.assertEqual(by_title[0].isbn, "333")

    def test_add_member(self):
        member = self.library.add_member("Supreet Kaur", "supreet@example.com")
        self.assertIsNotNone(member.member_id)
        self.assertEqual(member.email, "supreet@example.com")

    def test_issue_book_reduces_available_copies(self):
        book = self.library.add_book("Design Patterns", "GoF", "555", 1)
        member = self.library.add_member("Test User", "test@example.com")

        txn = self.library.issue_book(book.book_id, member.member_id)
        refreshed = self.library.get_book(book.book_id)

        self.assertEqual(refreshed.available_copies, 0)
        self.assertIsNone(txn.return_date)

    def test_issue_book_with_no_copies_raises(self):
        book = self.library.add_book("Rare Book", "Someone", "666", 1)
        m1 = self.library.add_member("Member One", "one@example.com")
        m2 = self.library.add_member("Member Two", "two@example.com")

        self.library.issue_book(book.book_id, m1.member_id)
        with self.assertRaises(NoCopiesAvailableError):
            self.library.issue_book(book.book_id, m2.member_id)

    def test_issue_book_invalid_book_raises(self):
        member = self.library.add_member("Ghost Reader", "ghost@example.com")
        with self.assertRaises(BookNotFoundError):
            self.library.issue_book(9999, member.member_id)

    def test_issue_book_invalid_member_raises(self):
        book = self.library.add_book("Some Book", "Author", "777", 1)
        with self.assertRaises(MemberNotFoundError):
            self.library.issue_book(book.book_id, 9999)

    def test_return_book_restores_available_copies(self):
        book = self.library.add_book("Effective Java", "Joshua Bloch", "888", 1)
        member = self.library.add_member("Returner", "returner@example.com")

        txn = self.library.issue_book(book.book_id, member.member_id)
        self.library.return_book(txn.transaction_id)

        refreshed = self.library.get_book(book.book_id)
        self.assertEqual(refreshed.available_copies, 1)

    def test_return_book_twice_raises(self):
        book = self.library.add_book("Double Return", "Author", "999", 1)
        member = self.library.add_member("Member X", "x@example.com")
        txn = self.library.issue_book(book.book_id, member.member_id)
        self.library.return_book(txn.transaction_id)

        with self.assertRaises(LibraryError):
            self.library.return_book(txn.transaction_id)

    def test_active_loans_for_member(self):
        book = self.library.add_book("Active Loan Book", "Author", "1000", 2)
        member = self.library.add_member("Loaner", "loaner@example.com")
        self.library.issue_book(book.book_id, member.member_id)

        loans = self.library.active_loans_for_member(member.member_id)
        self.assertEqual(len(loans), 1)
        self.assertFalse(loans[0].is_returned())


if __name__ == "__main__":
    unittest.main()
