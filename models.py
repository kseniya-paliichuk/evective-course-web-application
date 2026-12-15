from database import connect_db

class Student:
    #добавление новой заявки
    def add(full_name, group_name, grade, choices):
        db = connect_db()
        cursor = db.cursor()

        cursor.execute("""
            INSERT INTO students (full_name, group_name, average_grade)
            VALUES (?, ?, ?)
        """, (full_name, group_name, grade))

        student_id = cursor.lastrowid
        disciplines = Discipline.get_all()

        for discipline in disciplines:
            selected = choices.get(discipline["field_name"], 0)
            cursor.execute("""
                INSERT INTO student_disciplines
                (student_id, discipline_id, selected)
                VALUES (?, ?, ?)
            """, (student_id, discipline["id"], selected))

        db.commit()
        db.close()

    #получение всех студентов или поиск по имени и группе
    def get_all(search=""):
        db = connect_db()

        if search:
            students = db.execute("""
                SELECT * FROM students
                WHERE full_name LIKE ? OR group_name LIKE ?
                ORDER BY full_name
            """, ("%" + search + "%", "%" + search + "%")).fetchall()
        else:
            students = db.execute(
                "SELECT * FROM students ORDER BY full_name"
            ).fetchall()

        db.close()
        return students

    #получение одной записи
    def get_one(student_id):
        db = connect_db()
        student = db.execute(
            "SELECT * FROM students WHERE id = ?", (student_id,)
        ).fetchone()
        db.close()
        return student

    #получение выбора дисциплин конкретного студента
    def get_choices(student_id):
        db = connect_db()
        rows = db.execute("""
            SELECT disciplines.field_name, student_disciplines.selected
            FROM student_disciplines
            JOIN disciplines ON disciplines.id = student_disciplines.discipline_id
            WHERE student_disciplines.student_id = ?
        """, (student_id,)).fetchall()
        db.close()

        choices = {}
        for row in rows:
            choices[row["field_name"]] = row["selected"]
        return choices

    #изменение заявки
    def update(student_id, full_name, group_name, grade, choices):
        db = connect_db()
        db.execute("""
            UPDATE students
            SET full_name = ?, group_name = ?, average_grade = ?
            WHERE id = ?
        """, (full_name, group_name, grade, student_id))

        disciplines = db.execute("SELECT * FROM disciplines").fetchall()
        for discipline in disciplines:
            selected = choices.get(discipline["field_name"], 0)
            db.execute("""
                UPDATE student_disciplines
                SET selected = ?
                WHERE student_id = ? AND discipline_id = ?
            """, (selected, student_id, discipline["id"]))

        db.commit()
        db.close()

    #удаление заявки
    def delete(student_id):
        db = connect_db()
        db.execute("DELETE FROM students WHERE id = ?", (student_id,))
        db.commit()
        db.close()

    #получение студентов, выбравших конкретную дисциплину
    def get_by_discipline(field_name):
        db = connect_db()
        students = db.execute("""
            SELECT students.*
            FROM students
            JOIN student_disciplines
                ON students.id = student_disciplines.student_id
            JOIN disciplines
                ON disciplines.id = student_disciplines.discipline_id
            WHERE disciplines.field_name = ?
                AND student_disciplines.selected = 1
            ORDER BY students.average_grade DESC
        """, (field_name,)).fetchall()
        db.close()
        return students


class Discipline:
    #получение списка дисциплин
    def get_all():
        db = connect_db()
        disciplines = db.execute(
            "SELECT * FROM disciplines ORDER BY id"
        ).fetchall()
        db.close()
        return disciplines

    #получение дисциплины по её номеру
    def get_one(discipline_id):
        db = connect_db()
        discipline = db.execute(
            "SELECT * FROM disciplines WHERE id = ?", (discipline_id,)
        ).fetchone()
        db.close()
        return discipline

    #подсчёт количества желающих и сортировка дисциплин
    def get_statistics():
        db = connect_db()
        result = db.execute("""
            SELECT disciplines.id, disciplines.name, disciplines.field_name,
                   COUNT(student_disciplines.student_id) AS count
            FROM disciplines
            LEFT JOIN student_disciplines
                ON disciplines.id = student_disciplines.discipline_id
                AND student_disciplines.selected = 1
            GROUP BY disciplines.id
            ORDER BY count DESC
        """).fetchall()
        db.close()
        return result