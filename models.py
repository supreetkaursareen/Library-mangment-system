"""
models.py
---------
Object-Oriented domain models for the Library Management System.

These classes represent core entities. They intentionally hold data
plus small convenience behaviors, while the actual database work is
handled by the Library service class (library.py) to keep concerns
separated (data model vs. data access / business logic).
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Book:
    title: str
    author: str
    isbn: str
    total_copies: int = 1
    available_copies: int = 1
    book_id: Optional[int] = None

    def is_available(self) -> bool:
        return self.available_copies > 0

    def __str__(self) -> str:
        status = "Available" if self.is_available() else "Not available"
        return (f"[{self.book_id}] '{self.title}' by {self.author} "
                f"(ISBN: {self.isbn}) - {self.available_copies}/"
                f"{self.total_copies} copies - {status}")


@dataclass
class Member:
    name: str
    email: str
    member_id: Optional[int] = None

    def __str__(self) -> str:
        return f"[{self.member_id}] {self.name} <{self.email}>"


@dataclass
class Transaction:
    book_id: int
    member_id: int
    issue_date: str
    return_date: Optional[str] = None
    transaction_id: Optional[int] = None

    def is_returned(self) -> bool:
        return self.return_date is not None
