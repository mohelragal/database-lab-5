"""Portable checks for Lab 4 + 5 Part II. Uses SQLite to test SQL logic offline.

The submission targets MySQL 8.0.31+; run the actual SQL in MySQL as well.
"""
import ast
import re
import sqlite3
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]


def example_db():
    ddl = (ROOT / 'problem2_DDL.sql').read_text(encoding='utf8')
    dml = (ROOT / 'problem2_DML.sql').read_text(encoding='utf8')
    ddl = re.sub(r'(?m)^\s*(?:DROP DATABASE|CREATE DATABASE|USE library).*?;\s*$', '', ddl)
    ddl = re.sub(r'\bINT NOT NULL AUTO_INCREMENT\b', 'INTEGER PRIMARY KEY AUTOINCREMENT', ddl)
    ddl = re.sub(r'(?m)^\s*PRIMARY KEY \([^)]+\),?\s*$', '', ddl)
    ddl = re.sub(r'(INTEGER PRIMARY KEY AUTOINCREMENT),\s*\n\s*\)', r'\1\n)', ddl)
    ddl = re.sub(r',\s*\n(\s*\))', r'\n\1', ddl)
    ddl = ddl.replace('ENGINE=InnoDB', '')
    dml = re.sub(r'(?m)^\s*USE library;\s*$', '', dml)
    connection = sqlite3.connect(':memory:')
    connection.row_factory = sqlite3.Row
    connection.execute('PRAGMA foreign_keys=ON')
    connection.executescript(ddl)
    connection.executescript(dml)
    return connection


def query_sections(filename):
    text = (ROOT / filename).read_text(encoding='utf8')
    positions = list(re.finditer(r'(?m)^-- (F2\.\d(?:\([a-d]\))?)(?=\s|$)', text))
    return [(m.group(1), text[text.find('\n', m.end()) + 1: positions[i + 1].start() if i + 1 < len(positions) else len(text)].strip())
            for i, m in enumerate(positions)]


def execute_file_query(conn, content, old=False):
    sql = re.sub(r'(?m)^SET [^\n]*\n?', '', content).strip()
    sql = re.sub(r'(?m)^--[^\n]*(?:\n|$)', '', sql).strip()
    if old:
        sql = sql.replace("CONCAT('%', @title_keyword, '%')", "'%' || @title_keyword || '%'")
        params = {'title_keyword': '', 'minimum_price': 0,
                  'maximum_price': 100000, 'category_id': None}
    else:
        params = {}
    return conn.execute(sql, params).fetchall()


class Lab4Lab5SQLTests(unittest.TestCase):
    def setUp(self):
        self.conn = example_db()

    def tearDown(self):
        self.conn.close()

    def test_seven_tables_and_seed_counts(self):
        expected = {'AUTHOR': 6, 'PUBLISHER': 4, 'CATEGORY': 3,
                    'BOOK': 10, 'MEMBER': 6, 'LOAN': 14, 'REVIEW': 12}
        for table, count in expected.items():
            with self.subTest(table=table):
                self.assertEqual(self.conn.execute(f'SELECT COUNT(*) FROM `{table}`').fetchone()[0], count)
        self.assertEqual(self.conn.execute('SELECT COUNT(*) FROM book_details').fetchone()[0], 10)
        self.assertIsNone(self.conn.execute('SELECT return_date FROM LOAN WHERE loan_id=4').fetchone()[0])

    def test_lab4_queries_are_preserved_and_work(self):
        sections = query_sections('problem2_Lab4_Queries.sql')
        self.assertEqual(len(sections), 12)
        for tag, sql in sections:
            with self.subTest(query=tag):
                self.assertTrue(execute_file_query(self.conn, sql, old=True))

    def test_lab5_all_14_queries_run_and_produce_data(self):
        sections = query_sections('problem2_Queries.sql')
        self.assertEqual(len(sections), 14, [tag for tag, _ in sections])
        self.assertEqual(set(tag.split('(')[0] for tag, _ in sections),
                         {f'F2.{i}' for i in range(1, 7)})
        for tag, sql in sections:
            with self.subTest(query=tag):
                self.assertTrue(execute_file_query(self.conn, sql), f'{tag} returned no rows')

    def test_lab4_and_lab5_example_conditions(self):
        checks = {
            'two authors same country': '''SELECT country FROM AUTHOR GROUP BY country HAVING COUNT(*) >= 2''',
            'author with no books': '''SELECT a.author_id FROM AUTHOR a LEFT JOIN BOOK b ON a.author_id=b.author_id GROUP BY a.author_id HAVING COUNT(b.book_id)=0''',
            'author at least two books': '''SELECT author_id FROM BOOK GROUP BY author_id HAVING COUNT(*)>=2''',
            'author and publisher same country': '''SELECT a.author_id FROM AUTHOR a JOIN PUBLISHER p ON a.country=p.country''',
            'book between 15 and 20': '''SELECT book_id FROM BOOK WHERE price BETWEEN 15 AND 20''',
            'never borrowed book': '''SELECT book_id FROM BOOK b WHERE NOT EXISTS (SELECT 1 FROM LOAN l WHERE l.book_id=b.book_id)''',
            'member no loans': '''SELECT member_id FROM MEMBER m WHERE NOT EXISTS (SELECT 1 FROM LOAN l WHERE l.member_id=m.member_id)''',
            'unreturned loan': '''SELECT loan_id FROM LOAN WHERE return_date IS NULL''',
            'book priced above overall average': '''SELECT book_id FROM BOOK WHERE price>(SELECT AVG(price) FROM BOOK)''',
            'book with no reviews': '''SELECT book_id FROM BOOK b WHERE NOT EXISTS (SELECT 1 FROM REVIEW r WHERE r.book_id=b.book_id)''',
            'book with different review ratings': '''SELECT book_id FROM REVIEW GROUP BY book_id HAVING COUNT(*)>=2 AND COUNT(DISTINCT rating)>=2''',
            'book rated above all review ratings average': '''SELECT book_id FROM REVIEW GROUP BY book_id HAVING AVG(rating)>(SELECT AVG(rating) FROM REVIEW)''',
            'author country without publisher': '''SELECT country FROM AUTHOR EXCEPT SELECT country FROM PUBLISHER''',
            'category with varying book prices': '''SELECT category_id FROM BOOK GROUP BY category_id HAVING COUNT(DISTINCT price)>=2''',
            'above average member loan count': '''SELECT member_id FROM LOAN GROUP BY member_id HAVING COUNT(*) > (SELECT 1.0*COUNT(*)/(SELECT COUNT(*) FROM MEMBER) FROM LOAN)''',
        }
        for label, sql in checks.items():
            with self.subTest(condition=label):
                self.assertTrue(self.conn.execute(sql).fetchall(), label)

    def test_not_exists_matches_old_left_join_results(self):
        new_books = [r['book_id'] for r in self.conn.execute('''
            SELECT b.book_id FROM BOOK b WHERE NOT EXISTS
            (SELECT 1 FROM LOAN l WHERE l.book_id=b.book_id)''')]
        old_books = [r['book_id'] for r in self.conn.execute('''
            SELECT b.book_id FROM BOOK b LEFT JOIN LOAN l ON b.book_id=l.book_id
            WHERE l.loan_id IS NULL''')]
        self.assertEqual(new_books, old_books)
        new_members = [r['member_id'] for r in self.conn.execute('''
            SELECT m.member_id FROM MEMBER m WHERE NOT EXISTS
            (SELECT 1 FROM LOAN l WHERE l.member_id=m.member_id)''')]
        old_members = [r['member_id'] for r in self.conn.execute('''
            SELECT m.member_id FROM MEMBER m LEFT JOIN LOAN l ON m.member_id=l.member_id
            WHERE l.loan_id IS NULL''')]
        self.assertEqual(new_members, old_members)
        self.assertEqual(new_books, [10])
        self.assertEqual(new_members, [6])

    def test_rating_labels_and_averages(self):
        queries = query_sections('problem2_Queries.sql')
        summary = execute_file_query(self.conn, next(q for tag, q in queries if tag == 'F2.5(a)'))
        labels = {r['rating_label'] for r in summary}
        self.assertEqual(labels, {'Excellent', 'Good', 'Fair', 'No review'})
        zero = [r for r in summary if r['rating_label']=='No review']
        self.assertTrue(zero)
        self.assertTrue(all(r['review_count'] == 0 and r['average_rating'] == 0 for r in zero))
        self.assertGreater(len(execute_file_query(self.conn, next(q for tag, q in queries if tag == 'F2.5(b)'))), 0)

    def test_review_constraints(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("INSERT INTO REVIEW (book_id,member_id,rating,review_date) VALUES (10,6,0,'2026-10-30')")
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("INSERT INTO REVIEW (book_id,member_id,rating,review_date) VALUES (10,6,6,'2026-10-30')")
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("INSERT INTO REVIEW (book_id,member_id,rating,review_date) VALUES (1,1,3,'2026-10-30')")
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("INSERT INTO REVIEW (book_id,member_id,rating,review_date) VALUES (9999,1,3,'2026-10-30')")

    def test_book_and_author_deletions_cascade_to_reviews(self):
        self.assertGreater(self.conn.execute('SELECT COUNT(*) FROM REVIEW WHERE book_id=1').fetchone()[0], 0)
        self.conn.execute('DELETE FROM BOOK WHERE book_id=1')
        self.assertEqual(self.conn.execute('SELECT COUNT(*) FROM REVIEW WHERE book_id=1').fetchone()[0], 0)
        self.assertEqual(self.conn.execute('SELECT COUNT(*) FROM LOAN WHERE book_id=1').fetchone()[0], 0)
        self.conn.execute('DELETE FROM AUTHOR WHERE author_id=2')
        self.assertEqual(self.conn.execute('SELECT COUNT(*) FROM BOOK WHERE author_id=2').fetchone()[0], 0)
        self.assertEqual(self.conn.execute('SELECT COUNT(*) FROM REVIEW WHERE book_id IN (3,4,10)').fetchone()[0], 0)
        self.assertEqual(self.conn.execute('SELECT COUNT(*) FROM LOAN WHERE book_id IN (3,4,10)').fetchone()[0], 0)

    def test_all_literal_sql_in_web_app_compiles(self):
        code = (ROOT / 'website' / 'app.py').read_text(encoding='utf8')
        tree = ast.parse(code)
        count = 0
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in ('rows', 'one', 'change') and node.args
                    and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)):
                sql = node.args[0].value.replace('%s', '?')
                bindings = [1] * sql.count('?')
                with self.subTest(sql=sql[:60]):
                    self.conn.execute('EXPLAIN ' + sql, bindings).fetchall()
                count += 1
        self.assertGreaterEqual(count, 35)

    def test_templates_compile_and_lab5_pages_render(self):
        try:
            from jinja2 import Environment, FileSystemLoader, StrictUndefined
        except ImportError:
            self.skipTest('Jinja2 requires installing requirements.txt first')
        environment = Environment(loader=FileSystemLoader(str(ROOT/'website'/'templates')),
                                  undefined=StrictUndefined, autoescape=True)
        environment.filters['money'] = lambda v: '-' if v is None else f'{v:,.2f}'
        environment.globals.update(url_for=lambda endpoint, **kwargs: f'/{endpoint}',
                                   get_flashed_messages=lambda **kwargs: [],
                                   request=SimpleNamespace(endpoint='above_average'))
        for path in (ROOT/'website'/'templates').glob('*.html'):
            environment.get_template(path.name)
        sections = query_sections('problem2_Queries.sql')
        sql = [q for _, q in sections]
        datasets = [list(map(dict, execute_file_query(self.conn, q))) for q in sql]
        contexts = {
            'lab5_above_average.html': dict(books=datasets[0]),
            'lab5_never_borrowed.html': dict(books=datasets[1], members=datasets[2]),
            'lab5_best_category.html': dict(expensive=datasets[3], above_category=datasets[4]),
            'lab5_active_members.html': dict(average=datasets[5][0], members=datasets[6], authors=datasets[7]),
            'lab5_reviews.html': dict(summary=datasets[8], above_global=datasets[9]),
            'lab5_countries_people.html': dict(all_countries=datasets[10], both_countries=datasets[11],
                                               author_only=datasets[12], people=datasets[13])
        }
        for template_name, context in contexts.items():
            with self.subTest(template=template_name):
                markup = environment.get_template(template_name).render(**context)
                self.assertIn('</html>', markup)
                self.assertIn('<table>', markup)
                self.assertNotIn('Undefined', markup)


if __name__ == '__main__':
    unittest.main()
