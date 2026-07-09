"""
cli.py
------
Simple command-line interface for the Library Management System.
Run with: python cli.py
"""

from library import (
    Library, BookNotFoundError, MemberNotFoundError, NoCopiesAvailableError, LibraryError,
)

MENU = """
==== Library Management System ====
1. Add a book
2. Update a book
3. Search books
4. List all books
5. Add a member
6. Issue a book
7. Return a book
8. View a member's active loans
0. Exit
Choose an option: """


def main():
    library = Library()
    try:
        while True:
            choice = input(MENU).strip()

            if choice == "1":
                title = input("Title: ").strip()
                author = input("Author: ").strip()
                isbn = input("ISBN: ").strip()
                copies = int(input("Total copies: ").strip() or "1")
                book = library.add_book(title, author, isbn, copies)
                print(f"Added: {book}")

            elif choice == "2":
                book_id = int(input("Book ID to update: ").strip())
                field = input("Field to update (title/author/isbn/total_copies): ").strip()
                value = input("New value: ").strip()
                if field == "total_copies":
                    value = int(value)
                try:
                    updated = library.update_book(book_id, **{field: value})
                    print(f"Updated: {updated}")
                except BookNotFoundError as e:
                    print(f"Error: {e}")

            elif choice == "3":
                keyword = input("Search by title/author: ").strip()
                results = library.search_books(keyword)
                if not results:
                    print("No matching books found.")
                for b in results:
                    print(b)

            elif choice == "4":
                for b in library.list_books():
                    print(b)

            elif choice == "5":
                name = input("Member name: ").strip()
                email = input("Member email: ").strip()
                member = library.add_member(name, email)
                print(f"Added: {member}")

            elif choice == "6":
                book_id = int(input("Book ID: ").strip())
                member_id = int(input("Member ID: ").strip())
                try:
                    txn = library.issue_book(book_id, member_id)
                    print(f"Issued. Transaction ID: {txn.transaction_id}")
                except (BookNotFoundError, MemberNotFoundError, NoCopiesAvailableError) as e:
                    print(f"Error: {e}")

            elif choice == "7":
                txn_id = int(input("Transaction ID: ").strip())
                try:
                    txn = library.return_book(txn_id)
                    print(f"Returned on {txn.return_date}")
                except LibraryError as e:
                    print(f"Error: {e}")

            elif choice == "8":
                member_id = int(input("Member ID: ").strip())
                loans = library.active_loans_for_member(member_id)
                if not loans:
                    print("No active loans.")
                for t in loans:
                    print(f"Txn {t.transaction_id}: Book {t.book_id}, issued {t.issue_date}")

            elif choice == "0":
                print("Goodbye!")
                break

            else:
                print("Invalid option, try again.")
    finally:
        library.close()


if __name__ == "__main__":
    main()
