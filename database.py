"""Database access layer for Book Haven Library."""
from __future__ import annotations
import os
from contextlib import contextmanager

try:
    import mysql.connector
    from mysql.connector import Error
except ImportError:  # Gives a useful message if dependency is missing.
    mysql = None
    Error = Exception


class DatabaseError(RuntimeError):
    pass


class LibraryDatabase:
    def __init__(self):
        if mysql is None:
            raise DatabaseError("mysql-connector-python is not installed. Run: pip install -r requirements.txt")
        self.config = {
            "host": os.getenv("DB_HOST", "localhost"),
            "port": int(os.getenv("DB_PORT", "3306")),
            "user": os.getenv("DB_USER", "root"),
            "password": os.getenv("DB_PASSWORD", ""),
            "database": os.getenv("DB_NAME", "book_haven_library"),
        }

    @contextmanager
    def connection(self):
        conn = None
        try:
            conn = mysql.connector.connect(**self.config)
            yield conn
        except Error as exc:
            if conn and conn.is_connected():
                conn.rollback()
            raise DatabaseError(str(exc)) from exc
        finally:
            if conn and conn.is_connected():
                conn.close()

    def fetch_all(self, query, params=()):
        with self.connection() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute(query, params)
            rows = cur.fetchall()
            cur.close()
            return rows

    def fetch_one(self, query, params=()):
        rows = self.fetch_all(query, params)
        return rows[0] if rows else None

    def execute(self, query, params=()):
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(query, params)
            conn.commit()
            result = cur.lastrowid
            cur.close()
            return result

    def add_user(self, name, address, contact):
        return self.execute(
            "INSERT INTO users (name, address, contact_info) VALUES (%s, %s, %s)",
            (name, address, contact),
        )

    def add_book(self, isbn, title, author, edition):
        return self.execute(
            "INSERT INTO books (isbn, title, author, edition) VALUES (%s, %s, %s, %s)",
            (isbn, title, author, edition),
        )

    def issue_book(self, user_id, isbn):
        """Atomically issue an available book to an existing user."""
        from datetime import date, timedelta
        with self.connection() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT user_id FROM users WHERE user_id=%s", (user_id,))
            if not cur.fetchone():
                raise DatabaseError("No user exists with that ID.")
            cur.execute("SELECT isbn, title, borrowed_by FROM books WHERE isbn=%s FOR UPDATE", (isbn,))
            book = cur.fetchone()
            if not book:
                raise DatabaseError("Book not found.")
            if book["borrowed_by"] is not None:
                raise DatabaseError("This book is already issued.")
            today = date.today()
            due = today + timedelta(days=14)
            cur.execute("UPDATE books SET borrowed_by=%s, return_date=%s WHERE isbn=%s", (user_id, due, isbn))
            cur.execute(
                "INSERT INTO actions (user_id, isbn, action, borrow_date, date, title) VALUES (%s,%s,'Borrow',%s,NOW(),%s)",
                (user_id, isbn, today, book["title"]),
            )
            conn.commit()
            cur.close()
            return due

    def return_book(self, user_id, isbn):
        from datetime import date
        with self.connection() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT title, borrowed_by FROM books WHERE isbn=%s FOR UPDATE", (isbn,))
            book = cur.fetchone()
            if not book:
                raise DatabaseError("Book not found.")
            if book["borrowed_by"] is None:
                raise DatabaseError("This book is not currently issued.")
            if int(book["borrowed_by"]) != int(user_id):
                raise DatabaseError("This book is issued to a different user.")
            cur.execute(
                "SELECT transaction_id FROM actions WHERE isbn=%s AND user_id=%s AND action='Borrow' AND return_date IS NULL ORDER BY transaction_id DESC LIMIT 1",
                (isbn, user_id),
            )
            active = cur.fetchone()
            if not active:
                raise DatabaseError("No active issue record was found for this user and book.")
            today = date.today()
            cur.execute("UPDATE actions SET return_date=%s WHERE transaction_id=%s", (today, active["transaction_id"]))
            cur.execute("INSERT INTO actions (user_id, isbn, action, date, title) VALUES (%s,%s,'Return',NOW(),%s)",
                        (user_id, isbn, book["title"]))
            cur.execute("UPDATE books SET borrowed_by=NULL, return_date=NULL WHERE isbn=%s", (isbn,))
            conn.commit()
            cur.close()

    def dashboard_stats(self):
        row = self.fetch_one("""SELECT
            (SELECT COUNT(*) FROM books) AS total_books,
            (SELECT COUNT(*) FROM users) AS total_users,
            (SELECT COUNT(*) FROM books WHERE borrowed_by IS NULL) AS available_books,
            (SELECT COUNT(*) FROM books WHERE borrowed_by IS NOT NULL) AS issued_books""")
        return row or {"total_books": 0, "total_users": 0, "available_books": 0, "issued_books": 0}

    def books(self, search=""):
        term = f"%{search}%"
        return self.fetch_all("""SELECT b.isbn,b.title,b.author,b.edition,b.borrowed_by,b.return_date,
            u.name AS borrower FROM books b LEFT JOIN users u ON b.borrowed_by=u.user_id
            WHERE b.isbn LIKE %s OR b.title LIKE %s OR b.author LIKE %s ORDER BY b.title""",
            (term, term, term))

    def users(self, search=""):
        term = f"%{search}%"
        return self.fetch_all("SELECT user_id,name,address,contact_info FROM users WHERE name LIKE %s OR CAST(user_id AS CHAR) LIKE %s ORDER BY name", (term, term))

    def available_books(self):
        return self.fetch_all("SELECT isbn,title FROM books WHERE borrowed_by IS NULL ORDER BY title")

    def issued_books(self):
        return self.fetch_all("SELECT isbn,title,borrowed_by,return_date FROM books WHERE borrowed_by IS NOT NULL ORDER BY title")

    def activity(self, start_date=None, end_date=None):
        query = """SELECT a.transaction_id,a.user_id,COALESCE(u.name,'—') AS user_name,
            a.isbn,COALESCE(b.title,a.title,'—') AS book_title,a.action,a.borrow_date,a.return_date,a.date
            FROM actions a LEFT JOIN users u ON a.user_id=u.user_id LEFT JOIN books b ON a.isbn=b.isbn"""
        params = ()
        if start_date and end_date:
            query += " WHERE DATE(COALESCE(a.date,a.borrow_date)) BETWEEN %s AND %s"
            params = (start_date, end_date)
        query += " ORDER BY COALESCE(a.date,a.borrow_date) DESC, a.transaction_id DESC"
        return self.fetch_all(query, params)
