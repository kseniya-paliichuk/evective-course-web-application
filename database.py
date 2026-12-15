import sqlite3

#подключение к бдшке
def connect_db():
    connection = sqlite3.connect("fakultativ.db")
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

#создаются при запуске программы
def create_db():
    db = connect_db()
    cursor = db.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT,
            group_name TEXT,
            average_grade REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS disciplines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            field_name TEXT UNIQUE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_disciplines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            discipline_id INTEGER,
            selected INTEGER,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY (discipline_id) REFERENCES disciplines(id) ON DELETE CASCADE,
            UNIQUE(student_id, discipline_id)
        )
    """)

    disciplines = [
        ("Математика", "mathematics"),
        ("Физика", "physics"),
        ("Программирование", "programming"),
        ("Английский язык", "english"),
        ("Базы данных", "databases")
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO disciplines (name, field_name) VALUES (?, ?)",
        disciplines
    )
    db.commit()
    db.close()
