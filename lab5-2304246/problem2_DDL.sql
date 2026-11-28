-- Lab 5 - Part II, Problem 2. Includes the previous Lab 4 library tables.
-- MySQL 8.0.31+ is required for INTERSECT and EXCEPT in the queries.
-- Recreates ONLY the library database. Existing library data will be lost.
DROP DATABASE IF EXISTS library;
CREATE DATABASE library CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE library;

-- Keep the Lab 3 photo/cover columns for compatibility.
CREATE TABLE AUTHOR (
    author_id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(50) NOT NULL,
    photo VARCHAR(255) NULL,
    PRIMARY KEY (author_id)
) ENGINE=InnoDB;

CREATE TABLE PUBLISHER (
    publisher_id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(50) NOT NULL,
    PRIMARY KEY (publisher_id)
) ENGINE=InnoDB;

CREATE TABLE CATEGORY (
    category_id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    PRIMARY KEY (category_id)
) ENGINE=InnoDB;

CREATE TABLE BOOK (
    book_id INT NOT NULL AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    publish_year INT NOT NULL,
    author_id INT NOT NULL,
    publisher_id INT NOT NULL,
    category_id INT NOT NULL,
    cover VARCHAR(255) NULL,
    PRIMARY KEY (book_id),
    FOREIGN KEY (author_id) REFERENCES AUTHOR (author_id) ON DELETE CASCADE,
    FOREIGN KEY (publisher_id) REFERENCES PUBLISHER (publisher_id),
    FOREIGN KEY (category_id) REFERENCES CATEGORY (category_id)
) ENGINE=InnoDB;

CREATE TABLE `MEMBER` (
    member_id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    join_date DATE NOT NULL,
    PRIMARY KEY (member_id)
) ENGINE=InnoDB;

CREATE TABLE LOAN (
    loan_id INT NOT NULL AUTO_INCREMENT,
    book_id INT NOT NULL,
    member_id INT NOT NULL,
    loan_date DATE NOT NULL,
    return_date DATE NULL,
    PRIMARY KEY (loan_id),
    FOREIGN KEY (book_id) REFERENCES BOOK (book_id) ON DELETE CASCADE,
    FOREIGN KEY (member_id) REFERENCES `MEMBER` (member_id)
) ENGINE=InnoDB;


-- Lab 5: a member may review a book once, with a rating from 1 to 5.
CREATE TABLE REVIEW (
    review_id INT NOT NULL AUTO_INCREMENT,
    book_id INT NOT NULL,
    member_id INT NOT NULL,
    rating INT NOT NULL,
    review_date DATE NOT NULL,
    PRIMARY KEY (review_id),
    CONSTRAINT fk_review_book FOREIGN KEY (book_id) REFERENCES BOOK (book_id) ON DELETE CASCADE,
    CONSTRAINT fk_review_member FOREIGN KEY (member_id) REFERENCES `MEMBER` (member_id) ON DELETE CASCADE,
    CONSTRAINT chk_review_rating CHECK (rating BETWEEN 1 AND 5),
    CONSTRAINT uq_review_book_member UNIQUE (book_id, member_id)
) ENGINE=InnoDB;

-- Lab 5 bonus: reusable catalogue view, used in F2.1 and F2.3.
CREATE VIEW book_details AS
SELECT b.book_id, b.title, b.price, b.publish_year,
       b.author_id, a.name AS author_name,
       b.publisher_id, p.name AS publisher_name,
       b.category_id, c.name AS category_name
FROM BOOK AS b
JOIN AUTHOR AS a ON b.author_id = a.author_id
JOIN PUBLISHER AS p ON b.publisher_id = p.publisher_id
JOIN CATEGORY AS c ON b.category_id = c.category_id;
