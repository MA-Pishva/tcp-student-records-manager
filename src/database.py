from sqlite3 import connect


class Database:
    def __init__(self):
        self.mydb = connect("University.db")
        self.cursor = self.mydb.cursor()
        self.__create_table()
        self.mydb.commit()

    def __create_table(self):
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS Students (
            SSN INTEGER PRIMARY KEY,
            first_name TEXT,
            last_name TEXT,
            BCN INTEGER,
            course_1 FLOAT,
            course_2 FLOAT,
            course_3 FLOAT,
            course_4 FLOAT,
            course_5 FLOAT,
            faculty TEXT
        )''')

    @staticmethod
    def add(ssn, first_name, last_name, bcn, grade_1, grade_2, grade_3, grade_4, grade_5, faculty):
        with connect("University.db") as conn:
            cursor = conn.cursor()
            cursor.execute('''
            INSERT OR IGNORE INTO Students
            (ssn, first_name, last_name, bcn, course_1, course_2, course_3, course_4, course_5, faculty)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (ssn, first_name, last_name, bcn, grade_1, grade_2, grade_3, grade_4, grade_5, faculty))

    @staticmethod
    def average(faculty):
        with connect("University.db") as conn:
            cursor = conn.cursor()
            cursor.execute('''
            SELECT
                ssn,
                (course_1 + course_2 + course_3 + course_4 + course_5) / 5 AS Average
            FROM Students
            WHERE faculty = ?
            ''', (faculty,))
            return cursor.fetchall()

    @staticmethod
    def sort(faculty):
        with connect("University.db") as conn:
            cursor = conn.cursor()
            cursor.execute('''
            SELECT bcn,
                (course_1 + course_2 + course_3 + course_4 + course_5) / 5 AS Average
            FROM Students
            WHERE faculty = ?
            ORDER BY Average ASC
            ''', (faculty,))
            return cursor.fetchall()

    @staticmethod
    def max(faculty):
        with connect("University.db") as conn:
            cursor = conn.cursor()
            cursor.execute('''
            SELECT
                first_name,
                last_name,
                MAX((course_1 + course_2 + course_3 + course_4 + course_5) / 5) AS max_gpa
            FROM Students
            WHERE faculty = ?
            ''', (faculty,))
            return cursor.fetchall()

    @staticmethod
    def min(faculty):
        with connect("University.db") as conn:
            cursor = conn.cursor()
            cursor.execute('''
            SELECT
                first_name,
                last_name,
                MIN((course_1 + course_2 + course_3 + course_4 + course_5) / 5) AS min_gpa
            FROM Students
            WHERE faculty = ?
            ''', (faculty,))
            return cursor.fetchall()

    @staticmethod
    def delete(ssn, faculty):
        with connect("University.db") as conn:
            cursor = conn.cursor()
            cursor.execute('''
            DELETE FROM Students
            WHERE ssn = ? AND faculty = ?
            ''', (ssn, faculty))
            return cursor.fetchall()

    @staticmethod
    def update(ssn, first_name, last_name, bcn, grade_1, grade_2, grade_3, grade_4, grade_5, faculty):
        with connect("University.db") as conn:
            cursor = conn.cursor()
            cursor.execute('''
            UPDATE Students
            SET
                first_name = CASE WHEN ? <> '' THEN ? ELSE first_name END,
                last_name = CASE WHEN ? <> '' THEN ? ELSE last_name END,
                bcn = CASE WHEN ? <> '' THEN ? ELSE bcn END,
                course_1 = CASE WHEN ? <> '' THEN ? ELSE course_1 END,
                course_2 = CASE WHEN ? <> '' THEN ? ELSE course_2 END,
                course_3 = CASE WHEN ? <> '' THEN ? ELSE course_3 END,
                course_4 = CASE WHEN ? <> '' THEN ? ELSE course_4 END,
                course_5 = CASE WHEN ? <> '' THEN ? ELSE course_5 END
            WHERE ssn = ? AND faculty = ?
            ''', (first_name, first_name,
                  last_name, last_name,
                  bcn, bcn,
                  grade_1, grade_1,
                  grade_2, grade_2,
                  grade_3, grade_3,
                  grade_4, grade_4,
                  grade_5, grade_5,
                  ssn, faculty))
            return cursor.fetchall()

    @staticmethod
    def full_table(faculty):
        with connect("University.db") as conn:
            cursor = conn.cursor()
            cursor.execute('''
            SELECT *
            FROM Students
            WHERE faculty = ?
            ''', (faculty,))
            return cursor.fetchall()
