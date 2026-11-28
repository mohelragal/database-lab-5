-- Lab 5 Part II / Problem 2. Run AFTER problem2_DDL.sql and problem2_DML.sql.
-- Requires MySQL 8.0.31+ for INTERSECT and EXCEPT.
USE library;

-- F2.1 Above the average (scalar subquery + bonus book_details view).
SELECT v.title, v.price,
       (SELECT AVG(price) FROM BOOK) AS library_average_price
FROM book_details AS v
WHERE v.price > (SELECT AVG(price) FROM BOOK)
ORDER BY v.price DESC, v.title;

-- F2.2(a) Never-borrowed books (NOT EXISTS).
SELECT b.book_id, b.title
FROM BOOK AS b
WHERE NOT EXISTS (SELECT 1 FROM LOAN AS l WHERE l.book_id = b.book_id)
ORDER BY b.title;

-- F2.2(b) Members with no loans (NOT EXISTS).
SELECT m.member_id, m.name, m.email
FROM `MEMBER` AS m
WHERE NOT EXISTS (SELECT 1 FROM LOAN AS l WHERE l.member_id = m.member_id)
ORDER BY m.name;

-- F2.3(a) Most expensive book in each category (correlated subquery; ties included).
SELECT v.category_name AS category, v.title, v.price
FROM book_details AS v
WHERE v.price = (
    SELECT MAX(v2.price) FROM book_details AS v2
    WHERE v2.category_id = v.category_id
)
ORDER BY v.category_name, v.title;

-- F2.3(b) Books priced above the average of their own category.
SELECT v.category_name AS category, v.title, v.price
FROM book_details AS v
WHERE v.price > (
    SELECT AVG(v2.price) FROM book_details AS v2
    WHERE v2.category_id = v.category_id
)
ORDER BY v.category_name, v.price DESC, v.title;

-- F2.4(a) Average loans per member, including members with zero loans (derived table).
SELECT AVG(t.loan_count) AS average_loans_per_member
FROM (
    SELECT m.member_id, COUNT(l.loan_id) AS loan_count
    FROM `MEMBER` AS m
    LEFT JOIN LOAN AS l ON l.member_id = m.member_id
    GROUP BY m.member_id
) AS t;

-- F2.4(a) Members whose loan count is above that average (derived tables).
SELECT m.name AS member, COUNT(l.loan_id) AS loan_count,
       (SELECT AVG(t.loan_count)
        FROM (
            SELECT m2.member_id, COUNT(l2.loan_id) AS loan_count
            FROM `MEMBER` AS m2
            LEFT JOIN LOAN AS l2 ON l2.member_id = m2.member_id
            GROUP BY m2.member_id
        ) AS t) AS average_loans_per_member
FROM `MEMBER` AS m
LEFT JOIN LOAN AS l ON l.member_id = m.member_id
GROUP BY m.member_id, m.name
HAVING COUNT(l.loan_id) > (
            SELECT AVG(t.loan_count)
            FROM (
                SELECT m2.member_id, COUNT(l2.loan_id) AS loan_count
                FROM `MEMBER` AS m2
                LEFT JOIN LOAN AS l2 ON l2.member_id = m2.member_id
                GROUP BY m2.member_id
            ) AS t
        )
ORDER BY loan_count DESC, m.name;

-- F2.4(b) Authors with at least one book that has been borrowed (EXISTS).
SELECT a.author_id, a.name AS author
FROM AUTHOR AS a
WHERE EXISTS (
    SELECT 1 FROM BOOK AS b
    JOIN LOAN AS l ON l.book_id = b.book_id
    WHERE b.author_id = a.author_id
)
ORDER BY a.name;

-- F2.5(a) Every book, review count, average (0 if none), and rating label.
SELECT b.book_id, b.title,
       COUNT(r.review_id) AS review_count,
       COALESCE(ROUND(AVG(r.rating), 2), 0) AS average_rating,
       CASE
           WHEN COUNT(r.review_id) = 0 THEN 'No review'
           WHEN AVG(r.rating) >= 4.5 THEN 'Excellent'
           WHEN AVG(r.rating) >= 3.5 THEN 'Good'
           ELSE 'Fair'
       END AS rating_label
FROM BOOK AS b
LEFT JOIN REVIEW AS r ON r.book_id = b.book_id
GROUP BY b.book_id, b.title
ORDER BY b.title;

-- F2.5(b) Books whose average rating exceeds the average of all review ratings.
SELECT b.book_id, b.title, ROUND(AVG(r.rating), 2) AS average_rating
FROM BOOK AS b
JOIN REVIEW AS r ON r.book_id = b.book_id
GROUP BY b.book_id, b.title
HAVING AVG(r.rating) > (SELECT AVG(rating) FROM REVIEW)
ORDER BY average_rating DESC, b.title;

-- F2.6(a) Every country appearing in authors or publishers (UNION removes duplicates).
SELECT country FROM AUTHOR
UNION
SELECT country FROM PUBLISHER
ORDER BY country;

-- F2.6(b) Countries with both an author and a publisher (INTERSECT).
SELECT country FROM AUTHOR
INTERSECT
SELECT country FROM PUBLISHER
ORDER BY country;

-- F2.6(c) Countries with an author but no publisher (EXCEPT).
SELECT country FROM AUTHOR
EXCEPT
SELECT country FROM PUBLISHER
ORDER BY country;

-- F2.6(d) Names of authors and members, with a type column (UNION ALL).
SELECT name, 'Author' AS type FROM AUTHOR
UNION ALL
SELECT name, 'Member' AS type FROM `MEMBER`
ORDER BY name, type;
