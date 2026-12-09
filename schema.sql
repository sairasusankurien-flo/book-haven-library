-- Book Haven Library: clean MySQL schema
-- Run this script on a new/empty database. It creates the database and tables only.

CREATE DATABASE IF NOT EXISTS book_haven_library
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE book_haven_library;

CREATE TABLE IF NOT EXISTS users (
    user_id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(120) NOT NULL,
    address VARCHAR(255) NOT NULL,
    contact_info VARCHAR(120) NOT NULL,
    PRIMARY KEY (user_id),
    UNIQUE KEY uq_users_address (address)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS books (
    isbn VARCHAR(32) NOT NULL COMMENT 'Stores the library catalogue ID (for example LIB-0001)',
    title VARCHAR(255) NOT NULL,
    author VARCHAR(180) NOT NULL,
    edition VARCHAR(60) NOT NULL,
    borrowed_by INT NULL,
    return_date DATE NULL COMMENT 'Due date while the book is issued',
    PRIMARY KEY (isbn),
    KEY idx_books_title (title),
    CONSTRAINT fk_books_borrower FOREIGN KEY (borrowed_by)
      REFERENCES users(user_id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS actions (
    transaction_id BIGINT NOT NULL AUTO_INCREMENT,
    user_id INT NULL,
    isbn VARCHAR(32) NULL,
    action ENUM('Borrow','Return','Add User','Add Book') NOT NULL,
    borrow_date DATE NULL,
    return_date DATE NULL COMMENT 'Actual return date for a completed borrowing record',
    date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    title VARCHAR(255) NULL,
    PRIMARY KEY (transaction_id),
    KEY idx_actions_user (user_id),
    KEY idx_actions_isbn (isbn),
    KEY idx_actions_date (date),
    CONSTRAINT fk_actions_user FOREIGN KEY (user_id)
      REFERENCES users(user_id) ON UPDATE CASCADE ON DELETE SET NULL,
    CONSTRAINT fk_actions_book FOREIGN KEY (isbn)
      REFERENCES books(isbn) ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;
