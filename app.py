"""Book Haven Library — redesigned Tkinter + MySQL desktop application."""
from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass
from database import LibraryDatabase, DatabaseError

# Warm brown + cream palette
BG = "#f5f0e8"          # warm cream workspace
WHITE = "#fffdf9"       # soft ivory cards
INK = "#49352b"         # dark chocolate text
MUTED = "#88796b"       # warm muted text
GREEN = "#795548"        # walnut / primary accent (kept as legacy name)
GREEN_DARK = "#49352b"   # deep chocolate active state
PALE = "#eee4d8"         # pale beige buttons and surfaces
BORDER = "#e5d9cb"       # warm beige borders
TAN = "#b89576"          # muted tan accent

class BookHavenApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Book Haven Library")
        self.geometry("1180x760")
        self.minsize(960, 640)
        self.configure(bg=BG)
        try:
            self.db = LibraryDatabase()
        except DatabaseError as exc:
            messagebox.showerror("Database setup", str(exc))
            self.destroy()
            return
        self.current_page = None
        self._style()
        self._layout()
        self.show_dashboard()

    def _style(self):
        s = ttk.Style(self)
        try: s.theme_use("clam")
        except tk.TclError: pass
        s.configure("Treeview", background=WHITE, fieldbackground=WHITE, foreground=INK,
                    rowheight=34, borderwidth=0, font=("Segoe UI", 10))
        s.configure("Treeview.Heading", background="#eee4d8", foreground=GREEN_DARK,
                    font=("Segoe UI", 9, "bold"), relief="flat", padding=(9, 10))
        s.map("Treeview", background=[("selected", "#e6d8c5")], foreground=[("selected", INK)])
        s.configure("TCombobox", padding=8, fieldbackground=WHITE)

    def _layout(self):
        self.sidebar = tk.Frame(self, bg=GREEN, width=225)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        brand = tk.Frame(self.sidebar, bg=GREEN)
        brand.pack(fill="x", padx=22, pady=(28, 32))
        tk.Label(brand, text="BOOK HAVEN", bg=GREEN, fg=WHITE,
                 font=("Segoe UI", 17, "bold")).pack(anchor="w")
        tk.Label(brand, text="LIBRARY MANAGEMENT", bg=GREEN, fg="#e6d8c5",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(4, 0))
        tk.Frame(self.sidebar, bg="#b89576", height=1).pack(fill="x", padx=18, pady=(0, 18))
        self.nav_buttons = {}
        for key, label in [("dashboard", "Overview"), ("books", "Book inventory"),
                           ("users", "Members"), ("issue", "Issue a book"),
                           ("return", "Return a book"), ("reports", "Activity reports")]:
            btn = tk.Button(self.sidebar, text=f"  {label}", anchor="w", relief="flat",
                            bd=0, padx=18, pady=12, bg=GREEN, fg="#f5f0e8",
                            activebackground=GREEN_DARK, activeforeground=WHITE,
                            font=("Segoe UI", 10), cursor="hand2",
                            command=lambda page=key: self.navigate(page))
            btn.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[key] = btn
        tk.Label(self.sidebar, text="A little more knowledge\nevery day.", justify="left",
                 bg=GREEN, fg="#e6d8c5", font=("Segoe UI", 9)).pack(side="bottom", anchor="w", padx=24, pady=24)
        self.main = tk.Frame(self, bg=BG)
        self.main.pack(side="left", fill="both", expand=True)
        self.header = tk.Frame(self.main, bg=WHITE, height=72, highlightbackground=BORDER, highlightthickness=1)
        self.header.pack(fill="x")
        self.page_title = tk.Label(self.header, text="Overview", bg=WHITE, fg=INK,
                                   font=("Segoe UI", 17, "bold"))
        self.page_title.pack(side="left", padx=30, pady=20)
        tk.Label(self.header, text="BOOK HAVEN  /  ADMIN", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(side="right", padx=30)
        self.content = tk.Frame(self.main, bg=BG)
        self.content.pack(fill="both", expand=True, padx=28, pady=24)

    def navigate(self, page):
        {"dashboard": self.show_dashboard, "books": self.show_books, "users": self.show_users,
         "issue": self.show_issue, "return": self.show_return, "reports": self.show_reports}[page]()

    def _page(self, title, key):
        self.current_page = key
        self.page_title.config(text=title)
        for k, b in self.nav_buttons.items():
            b.config(bg=GREEN_DARK if k == key else GREEN, fg=WHITE if k == key else "#f5f0e8")
        for w in self.content.winfo_children(): w.destroy()

    def _heading(self, parent, title, subtitle=None):
        tk.Label(parent, text=title, bg=BG, fg=INK, font=("Segoe UI", 19, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(parent, text=subtitle, bg=BG, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 16))

    def _button(self, parent, text, command, primary=True):
        return tk.Button(parent, text=text, command=command, relief="flat", bd=0,
                         bg=GREEN if primary else PALE, fg=WHITE if primary else GREEN_DARK,
                         activebackground=GREEN_DARK if primary else "#e6d8c5",
                         activeforeground=WHITE if primary else GREEN_DARK,
                         font=("Segoe UI", 9, "bold"), padx=15, pady=9, cursor="hand2")

    def _card(self, parent, label, value, note):
        card = tk.Frame(parent, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        card.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Label(card, text=label.upper(), bg=WHITE, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=17, pady=(15, 3))
        tk.Label(card, text=str(value), bg=WHITE, fg=INK, font=("Segoe UI", 23, "bold")).pack(anchor="w", padx=17)
        tk.Label(card, text=note, bg=WHITE, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w", padx=17, pady=(2, 15))

    def _table(self, parent, columns, headings, widths=None):
        wrap = tk.Frame(parent, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        wrap.pack(fill="both", expand=True, pady=(12, 0))
        tree = ttk.Treeview(wrap, columns=columns, show="headings")
        for i, (col, heading) in enumerate(zip(columns, headings)):
            tree.heading(col, text=heading)
            tree.column(col, width=(widths[i] if widths else 130), anchor="w")
        sy = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        sx = ttk.Scrollbar(wrap, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        tree.grid(row=0, column=0, sticky="nsew")
        sy.grid(row=0, column=1, sticky="ns")
        sx.grid(row=1, column=0, sticky="ew")
        wrap.grid_rowconfigure(0, weight=1); wrap.grid_columnconfigure(0, weight=1)
        return tree

    def _error(self, exc):
        messagebox.showerror("Something went wrong", str(exc), parent=self)

    def show_dashboard(self):
        self._page("Overview", "dashboard")
        self._heading(self.content, "Good day, librarian", "Here's what's happening in your library today.")
        try: stats = self.db.dashboard_stats()
        except DatabaseError as exc: self._error(exc); return
        cards = tk.Frame(self.content, bg=BG); cards.pack(fill="x")
        self._card(cards, "Total books", stats["total_books"], "Titles in your collection")
        self._card(cards, "Members", stats["total_users"], "Registered library members")
        self._card(cards, "Available", stats["available_books"], "Ready to be borrowed")
        self._card(cards, "Currently issued", stats["issued_books"], "Books with members")
        row = tk.Frame(self.content, bg=BG); row.pack(fill="x", pady=(24, 12))
        tk.Label(row, text="Quick actions", bg=BG, fg=INK, font=("Segoe UI", 13, "bold")).pack(side="left")
        actions = tk.Frame(self.content, bg=BG); actions.pack(fill="x")
        for label, page in [("+ Add a book", "books"), ("+ Register member", "users"), ("Issue a book", "issue"), ("Return a book", "return")]:
            self._button(actions, label, lambda p=page: self.navigate(p), primary=(page in ("issue", "books"))).pack(side="left", padx=(0, 10))
        tk.Label(self.content, text="Recent activity", bg=BG, fg=INK, font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(25, 0))
        tree = self._table(self.content, ("when", "member", "book", "action"), ("Date", "Member", "Book", "Activity"), (150, 180, 300, 120))
        try:
            for r in self.db.activity()[:8]: tree.insert("", "end", values=(r["date"] or r["borrow_date"], r["user_name"], r["book_title"], r["action"]))
        except DatabaseError as exc: self._error(exc)

    def show_books(self):
        self._page("Book inventory", "books")
        self._heading(self.content, "Book inventory", "Add, search and monitor the books in your collection.")
        bar = tk.Frame(self.content, bg=BG); bar.pack(fill="x")
        search = tk.Entry(bar, font=("Segoe UI", 10), relief="solid", bd=1, width=34)
        search.pack(side="left", ipady=8, padx=(0, 10)); search.insert(0, "Search title, author or catalogue ID")
        self._button(bar, "+ Add book", self.add_book_dialog).pack(side="right")
        tree = self._table(self.content, ("isbn", "title", "author", "edition", "status", "borrower", "due"),
                           ("Catalogue ID", "Title", "Author", "Edition", "Status", "Borrowed by", "Due date"),
                           (155, 230, 170, 90, 100, 150, 110))
        def load(*_):
            tree.delete(*tree.get_children())
            try:
                for b in self.db.books(search.get() if search.get() != "Search title, author or catalogue ID" else ""):
                    status = "Issued" if b["borrowed_by"] is not None else "Available"
                    tree.insert("", "end", values=(b["isbn"], b["title"], b["author"], b["edition"], status, b["borrower"] or "—", b["return_date"] or "—"))
            except DatabaseError as exc: self._error(exc)
        search.bind("<KeyRelease>", load); load()

    def show_users(self):
        self._page("Members", "users")
        self._heading(self.content, "Library members", "Manage registered members and their contact details.")
        bar = tk.Frame(self.content, bg=BG); bar.pack(fill="x")
        search = tk.Entry(bar, font=("Segoe UI", 10), relief="solid", bd=1, width=34)
        search.pack(side="left", ipady=8, padx=(0, 10)); search.insert(0, "Search by name or member ID")
        self._button(bar, "+ Register member", self.add_user_dialog).pack(side="right")
        tree = self._table(self.content, ("id", "name", "address", "contact"), ("Member ID", "Name", "Address", "Contact"), (100, 190, 330, 180))
        def load(*_):
            tree.delete(*tree.get_children())
            try:
                for u in self.db.users(search.get() if search.get() != "Search by name or member ID" else ""):
                    tree.insert("", "end", values=(u["user_id"], u["name"], u["address"], u["contact_info"]))
            except DatabaseError as exc: self._error(exc)
        search.bind("<KeyRelease>", load); load()

    def _form_dialog(self, title, fields, submit_label, on_submit):
        win = tk.Toplevel(self); win.title(title); win.configure(bg=WHITE); win.resizable(False, False)
        win.transient(self); win.grab_set()
        body = tk.Frame(win, bg=WHITE, padx=26, pady=22); body.pack(fill="both", expand=True)
        tk.Label(body, text=title, bg=WHITE, fg=INK, font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 18))
        entries = {}
        for i, (key, label) in enumerate(fields, 1):
            tk.Label(body, text=label, bg=WHITE, fg=MUTED, font=("Segoe UI", 9, "bold")).grid(row=i, column=0, sticky="w", pady=7, padx=(0, 16))
            e = tk.Entry(body, width=34, font=("Segoe UI", 10), relief="solid", bd=1)
            e.grid(row=i, column=1, ipady=7, pady=7); entries[key] = e
        def save():
            data = {k: v.get().strip() for k, v in entries.items()}
            if not all(data.values()): messagebox.showwarning("Missing information", "Please complete every field.", parent=win); return
            try:
                on_submit(data)
                messagebox.showinfo("Saved", "The record was saved successfully.", parent=win)
                win.destroy(); self.navigate(self.current_page)
            except DatabaseError as exc: messagebox.showerror("Could not save", str(exc), parent=win)
        self._button(body, submit_label, save).grid(row=len(fields)+1, column=0, columnspan=2, sticky="ew", pady=(18, 0))
        win.update_idletasks(); win.geometry(f"{win.winfo_reqwidth()}x{win.winfo_reqheight()}")

    def add_book_dialog(self):
        self._form_dialog("Add a book", [("isbn","Catalogue ID"),("title","Book title"),("author","Author"),("edition","Edition / year")],
                          "Save book", lambda d: self.db.add_book(d["isbn"], d["title"], d["author"], d["edition"]))

    def add_user_dialog(self):
        self._form_dialog("Register a member", [("name","Full name"),("address","Address"),("contact","Contact number / email")],
                          "Register member", lambda d: self.db.add_user(d["name"], d["address"], d["contact"]))

    def show_issue(self):
        self._page("Issue a book", "issue")
        self._heading(self.content, "Issue a book", "A book is issued for 14 days. Select the member and an available title.")
        self._circulation_form(issue=True)

    def show_return(self):
        self._page("Return a book", "return")
        self._heading(self.content, "Return a book", "Record a return and make the title available again.")
        self._circulation_form(issue=False)

    def _circulation_form(self, issue):
        panel = tk.Frame(self.content, bg=WHITE, padx=25, pady=24, highlightbackground=BORDER, highlightthickness=1)
        panel.pack(anchor="nw", fill="x")
        try:
            members = self.db.users()
            books = self.db.available_books() if issue else self.db.issued_books()
        except DatabaseError as exc: self._error(exc); return
        tk.Label(panel, text="Member ID", bg=WHITE, fg=MUTED, font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w", pady=8)
        member = ttk.Combobox(panel, state="readonly", width=48, values=[f'{m["user_id"]} — {m["name"]}' for m in members])
        member.grid(row=1, column=0, sticky="w", ipady=5, pady=(0, 15))
        tk.Label(panel, text="Book", bg=WHITE, fg=MUTED, font=("Segoe UI", 9, "bold")).grid(row=2, column=0, sticky="w", pady=8)
        book = ttk.Combobox(panel, state="readonly", width=48, values=[f'{b["isbn"]} — {b["title"]}' for b in books])
        book.grid(row=3, column=0, sticky="w", ipady=5, pady=(0, 20))
        if not members or not books:
            tk.Label(panel, text="No eligible members or books found. Add a member/book first, or check current issue status.", bg=WHITE, fg=MUTED).grid(row=4, column=0, sticky="w", pady=(0, 12))
        def submit():
            if not member.get() or not book.get(): messagebox.showwarning("Select details", "Choose a member and a book.", parent=self); return
            user_id = member.get().split(" — ", 1)[0]
            isbn = book.get().split(" — ", 1)[0]
            try:
                if issue:
                    due = self.db.issue_book(user_id, isbn)
                    messagebox.showinfo("Book issued", f"Book issued successfully. Due date: {due}", parent=self)
                else:
                    self.db.return_book(user_id, isbn)
                    messagebox.showinfo("Book returned", "The book has been returned successfully.", parent=self)
                self.show_dashboard()
            except DatabaseError as exc: self._error(exc)
        self._button(panel, "Confirm issue" if issue else "Confirm return", submit).grid(row=5, column=0, sticky="w")

    def show_reports(self):
        self._page("Activity reports", "reports")
        self._heading(self.content, "Activity reports", "Review borrowing and return history.")
        bar = tk.Frame(self.content, bg=BG); bar.pack(fill="x")
        tk.Label(bar, text="From (YYYY-MM-DD)", bg=BG, fg=MUTED).pack(side="left")
        start = tk.Entry(bar, width=13, relief="solid", bd=1); start.insert(0, date.today().replace(day=1).isoformat()); start.pack(side="left", padx=8, ipady=6)
        tk.Label(bar, text="To (YYYY-MM-DD)", bg=BG, fg=MUTED).pack(side="left")
        end = tk.Entry(bar, width=13, relief="solid", bd=1); end.insert(0, date.today().isoformat()); end.pack(side="left", padx=8, ipady=6)
        tree = self._table(self.content, ("date", "member", "book", "isbn", "action"), ("Date", "Member", "Book", "Catalogue ID", "Action"), (150, 170, 260, 170, 100))
        def load():
            tree.delete(*tree.get_children())
            try:
                rows = self.db.activity(start.get().strip(), end.get().strip())
                for r in rows: tree.insert("", "end", values=(r["date"] or r["borrow_date"] or "—", r["user_name"], r["book_title"], r["isbn"] or "—", r["action"]))
            except (DatabaseError, ValueError) as exc: self._error(exc)
        self._button(bar, "Apply dates", load).pack(side="left", padx=8)
        load()

    def on_close(self): self.destroy()

if __name__ == "__main__":
    app = BookHavenApp()
    if app.winfo_exists(): app.mainloop()
