import sqlite3


def connect_db():
    return sqlite3.connect("tasks.db")


def create_table():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task TEXT NOT NULL,
        completed INTEGER DEFAULT 0,
        due_date TEXT,
        priority TEXT DEFAULT 'Medium',
        category TEXT DEFAULT 'Other'
    )
    """)

    connection.commit()

    cursor.execute("PRAGMA table_info(tasks)")
    columns = [column[1] for column in cursor.fetchall()]

    if "priority" not in columns:
        cursor.execute(
            "ALTER TABLE tasks ADD COLUMN priority TEXT DEFAULT 'Medium'"
        )
        connection.commit()

    if "category" not in columns:
        cursor.execute(
            "ALTER TABLE tasks ADD COLUMN category TEXT DEFAULT 'Other'"
        )
        connection.commit()

    connection.close()


def add_task(task, due_date, priority, category):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO tasks (task, due_date, priority, category) VALUES (?, ?, ?, ?)",
        (task, due_date, priority, category)
    )

    connection.commit()
    connection.close()


def get_tasks():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM tasks")
    tasks = cursor.fetchall()

    connection.close()
    return tasks


def update_task(task_id, new_task, priority, category):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "UPDATE tasks SET task = ?, priority = ?, category = ? WHERE id = ?",
        (new_task, priority, category, task_id)
    )

    connection.commit()
    connection.close()


def delete_task(task_id):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )

    connection.commit()
    connection.close()


def mark_task_completed(task_id):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "UPDATE tasks SET completed = 1 WHERE id = ?",
        (task_id,)
    )

    connection.commit()
    connection.close()


def task_exists(task_id):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT id FROM tasks WHERE id = ?",
        (task_id,)
    )

    task = cursor.fetchone()
    connection.close()

    return task is not None


def search_tasks(keyword):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM tasks WHERE task LIKE ?",
        ("%" + keyword + "%",)
    )

    tasks = cursor.fetchall()
    connection.close()

    return tasks
