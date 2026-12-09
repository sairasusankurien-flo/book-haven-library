# Book Haven Library

A desktop library management application built with **Python, Tkinter and MySQL**. Book Haven provides a warm, minimal brown-and-cream interface for managing a library catalogue, members, borrowing, returns and circulation history.

## Screenshots

### Overview
![Book Haven dashboard](screenshots/dashboard.png)

### Book inventory
![Book inventory](screenshots/book-inventory.png)

### Activity reports
![Activity reports](screenshots/activity-reports.png)

## Features

- Dashboard showing total books, members, available titles and currently issued titles.
- Add books and search the catalogue by title, author or catalogue ID.
- Register members and search by name or member ID.
- Issue available books to registered members with a 14-day loan period.
- Return books with member/book ownership validation.
- Hide already-issued books from the issue dropdown.
- Activity history for borrowing and returns, with date-range filtering.
- MySQL transaction handling for issue and return operations.
- Input validation for required fields and invalid circulation actions.

## Tech stack

- Python 3.10 or later
- Tkinter / ttk (desktop UI)
- MySQL 8.0 or later
- `mysql-connector-python`
- `python-dotenv` for local environment configuration

## Setup on Windows

### 1. Install prerequisites

Install Python 3.10+ and MySQL Server. MySQL Workbench is optional but useful for running the SQL setup script. Ensure Tkinter is included with your Python installation.

### 2. Get the project

Clone the repository or download it as a ZIP and extract it. Open the project folder in PyCharm or another Python IDE.

### 3. Create and activate a virtual environment

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 4. Install Python dependencies

```powershell
python -m pip install -r requirements.txt
```

### 5. Create the database

Open `schema.sql` in MySQL Workbench and execute it. This creates the `book_haven_library` database and its three tables (`users`, `books`, and `actions`). It does not insert personal data or demo members/books.

### 6. Configure the database connection

Copy `.env.example` to a new file named `.env` in the project root, then enter your local MySQL credentials:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=book_haven_library
```

Keep `.env` private. It is excluded from Git by `.gitignore`; never commit database passwords or real member details.

### 7. Run the application

```powershell
python app.py
```

Use the application to register members and add books before testing issue/return workflows.

## Project structure

```text
book-haven-library/
├── app.py                 # Tkinter interface and navigation
├── database.py            # MySQL connection and data operations
├── schema.sql             # Clean database schema
├── requirements.txt       # Python dependencies
├── .env.example           # Safe configuration template
├── .gitignore             # Excludes secrets and local files
├── screenshots/           # Application screenshots
└── tests/                 # Testing notes
```

## Database note: catalogue IDs

The existing database schema uses a column named `isbn` for the book's unique identifier. In the application interface it is presented as **Catalogue ID**, because this project uses internal IDs such as `LIB-0001` rather than claiming those identifiers are real ISBNs.

## Manual testing

The project owner has manually checked the following workflows in the desktop application:

- Registering members and adding books.
- Searching the catalogue.
- Issuing and returning a book.
- Confirming an issued book is not offered in the available-books dropdown.
- Reviewing activity history and filtering by date.
- Checking validation for incomplete forms and invalid return attempts.

Database integration should be re-tested after installing the project on a different machine or MySQL server.

## Security and privacy

- Do not commit `.env`, database dumps, real member contact details, or private records.
- The included schema starts with empty tables.
- Use fictional data when recording screenshots or demonstrations.

## Future improvements

- Edit and archive book/member records.
- Export circulation reports to CSV.
- Add overdue indicators and configurable loan periods.
- Add automated tests using a dedicated test database.

## License

No license has been added. Add a license only after deciding how you want others to use and redistribute this project.
