# Lab 4 + Lab 5 — Combined Part II (Problem 2)

**Cumulative Lab 4 and Lab 5 Part II library project**, built with Python Flask, HTML/CSS and MySQL. The Lab 5 database extends Lab 4: all six original tables and seed data are retained, the `REVIEW` table and review data are added, all six Lab 4 website pages remain available, and all six Lab 5 pages are added.

**Use the updated Lab 5 `problem2_DDL.sql` and `problem2_DML.sql` as the single setup scripts for both labs.** They include the Lab 4 database plus the Lab 5 review extension. Do not run an older Lab 4 DDL/DML afterward, because it would recreate or overwrite the database without the Lab 5 additions.

## Team (from the previous project)

- Mohamed hassan elragal — 2304246
- Mohamed Ashraf kamel — 2304059

> Check the names and IDs before submitting. Lab 5's assignment specifies groups of three; add your third member if applicable.

## Requirements

- **MySQL Server 8.0.31 or newer** (`INTERSECT` and `EXCEPT` are used in F2.6).
- Python 3.10 or newer.
- MySQL Workbench and Visual Studio Code are convenient but optional.

To check your MySQL server version in Workbench, execute:

```sql
SELECT VERSION();
```

## Folder contents

```text
lab5-2304246/
├── problem2_DDL.sql               Create 7 tables + book_details VIEW (Lab 5 bonus)
├── problem2_DML.sql               Lab 4 data + 12 book reviews
├── problem2_Queries.sql           Lab 5 F2.1–F2.6 SQL (14 executable SELECT statements)
├── problem2_Lab4_Queries.sql      Preserved Lab 4 F2.1–F2.6 SQL
├── problem2_Verify.sql            Checks the seven tables and sample-data counts
├── START_HERE.txt                 Short setup order and run commands
├── README.md
├── .gitignore
└── website/
    ├── app.py                     Lab 4 and Lab 5 Flask pages (no ORM)
    ├── requirements.txt
    ├── .env.example               Copy to .env (do not upload .env)
    ├── static/style.css
    ├── templates/                 Lab 4 + 6 new Lab 5 HTML pages
    └── tests/test_sql.py          Portable query and template checks
```

## Setup from the beginning (Windows)

### 1. Create the database

Open MySQL Workbench, connect to your MySQL server, then choose **File → Open SQL Script** and execute these files, **in order**:

1. `problem2_DDL.sql` — creates the complete `library` database with **7 tables** and the `book_details` view.
2. `problem2_DML.sql` — inserts all sample records, including 12 reviews.
3. `problem2_Verify.sql` — recommended: checks that all seven tables and expected seed rows exist.
4. `problem2_Queries.sql` — optional: runs the Lab 5 F2.1–F2.6 queries.

You can also run the preserved `problem2_Lab4_Queries.sql` to check the earlier Lab 4 F2.1–F2.6 queries. Both query files use the same cumulative Lab 5 database.

**WARNING:** `problem2_DDL.sql` starts with `DROP DATABASE IF EXISTS library;`. Running it deletes your previous `library` database, including any books or records you added manually. **Back up your existing data before running it.** If you previously used the Lab 4 demo data without custom changes, the new DML recreates that sample data plus the Lab 5 review data. Do not execute DML twice without recreating the database, because IDs and email addresses are unique.

Check that you now have these seven tables:

```sql
USE library;
SHOW TABLES;
SELECT COUNT(*) AS review_count FROM REVIEW;  -- expected: 12
SELECT COUNT(*) AS book_count FROM book_details; -- expected: 10
```

The tables are `AUTHOR`, `PUBLISHER`, `CATEGORY`, `BOOK`, `MEMBER`, `LOAN`, and `REVIEW`. The `book_details` object is a **view**, not an eighth table.

### 2. Install Python requirements

Open this project folder (`lab5-2304246`) in VS Code. Open a new terminal and run:

```powershell
cd website
python -m pip install -r requirements.txt
```

### 3. Configure MySQL connection

While still in the `website` directory, run:

```powershell
Copy-Item .env.example .env
```

Open the new `website/.env` in VS Code and set `DB_PASSWORD` to your own MySQL password. If required, change `DB_USER`, `DB_HOST`, or `DB_PORT` as well. Set `SECRET_KEY` to a long random string. Do not paste your password into GitHub or the README. You do not need to configure `.env` again on every run.

### 4. Start the website

```powershell
python app.py
```

Open **http://127.0.0.1:5000** in a browser. Both **Lab 4** and **Lab 5** navigation sections appear at the top. Keep the terminal running while using the website. Press `Ctrl+C` to stop.

On later runs, open the `website` directory in your terminal and run `python app.py` again. You do **not** need to reinstall packages or rebuild the database each time.

## Lab 5 Part II pages (new)

| Question | Page URL | What it shows / SQL |
|---|---|---|
| F2.1 | `/lab5/above-average` | Books more expensive than library average; scalar subquery; uses `book_details` view |
| F2.2 | `/lab5/never-borrowed` | Unborrowed books and members with no loans, using `NOT EXISTS` |
| F2.3 | `/lab5/best-category` | Most expensive book per category, books above their own category average; correlated subqueries; uses the view |
| F2.4 | `/lab5/active-members` | Average loans per member (including zero), members above average, authors whose books were borrowed; derived tables and `EXISTS` |
| F2.5 | `/lab5/reviews` | Review counts, averages, rating labels, books rated above the overall review average; `LEFT JOIN`, `CASE`, `COALESCE`, `HAVING` |
| F2.6 | `/lab5/countries-people` | Country sets and combined authors/members list; `UNION`, `INTERSECT`, `EXCEPT`, `UNION ALL` |

The `REVIEW` table has a primary key, two foreign keys, `CHECK (rating BETWEEN 1 AND 5)`, `UNIQUE(book_id,member_id)` and `ON DELETE CASCADE` for books. Deleting an author also deletes that author's books and their loans/reviews through the existing cascades.

**Lab 5 bonus implemented:** `book_details` view is created in `problem2_DDL.sql` and used in Lab 5 F2.1 and F2.3 (both the website and `problem2_Queries.sql`).

## Original Lab 4 pages (kept)

| Question | Page URL | Description |
|---|---|---|
| F2.1 | `/search` | Title, price and category search (PyMySQL placeholders) |
| F2.2 | `/catalogue` | Books with author, publisher, category names |
| F2.3 | `/reports` | Books per category, prolific authors, library price totals |
| F2.4 | `/loans` | Unreturned loans, members without loans, never-borrowed books |
| F2.5 | `/most-borrowed` | Top three borrowed books and top member |
| F2.6 | `/authors-and-books` | Author counts and books with same-country author/publisher |
| Older Lab 3 basic pages | `/library` | List, add, edit and delete books and authors |

Lab 4 query statements are backed up separately in `problem2_Lab4_Queries.sql` to avoid mixing the two labs' F2.1–F2.6 comments. The required `problem2_Queries.sql` holds **Lab 5's** queries only.

## Seed data

- 6 authors, 4 publishers, 3 categories, 10 books, 6 members, 14 loans, **12 reviews**.
- Original Lab 4 author/book/loan rows retained; one additional author from **Canada** has no corresponding publisher.
- Includes unreviewed books, multiple ratings for a book, a high-rated book, unequal category prices, a never-borrowed book, a member with no loans, and members above/below the overall loans-per-member average.
- The sample results are designed to exercise every Lab 5 query.

## Tests

After installing the website requirements, run from inside `website`:

```powershell
python -m unittest discover -s tests -v
```

The included tests check both sets of queries using a temporary **SQLite** database, the seed-data cases, the 1–5 and unique-review constraints, cascade deletions, the literal SQL in the Flask application, and the Lab 5 Jinja templates. They do **not** replace real MySQL 8.0.31+ and Flask testing. To verify the full site, import the scripts into MySQL and click through all 12 Lab 4 and Lab 5 pages.

## Scope and submission

This ZIP contains **the combined Lab 4 + Lab 5 Problem 2 / Part II project**: the Lab 4 schema/data are carried forward into the Lab 5 seven-table schema, the Lab 4 SQL queries are preserved separately, and both sets of website pages are included. **Problem 1 / Part I is not included** because the Lab 4/Lab 5 Problem 1 DDL, DML and answer files were not provided in this project. The full Lab 5 assignment also requires `problem1_DDL.sql`, `problem1_DML.sql` and `problem1_Answers.txt`; add your completed Part I files separately before submitting the entire lab.

This update is based on the earlier `Lab4_Part2_Final.zip` supplied in the conversation; it does not automatically change the existing GitHub repository. To update that repository, copy the new project contents into your local repository, commit and push them. Check that `website/.env` is not committed (`.gitignore` excludes it).
