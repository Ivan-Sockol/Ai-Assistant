import sqlite3
from pathlib import Path

# 1. Находим папку, где лежит db.py
BASE_DIR = Path(__file__).resolve().parent
# 2. Создаем путь к файлу БД (он будет лежать в той же папке)
DB_PATH = BASE_DIR / "app.db"

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                status TEXT DEFAULT 'pending'
            )
"""
        )
        conn.commit()

def add_task(title: str):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO tasks (title) VALUES (?)""", (title,))
        conn.commit()
        return f"Задача '{title}' успешно создана (ID: {cursor.lastrowid})"

def get_all_tasks():
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """SELECT * FROM tasks"""
        )
        rows = cursor.fetchall()
        if not rows:
            return "Список задач пуст"
        return "/n".join([f"ID {r[0]}: {r[1]} ({r[2]})" for r in rows])

def complete_task(task_id: int):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """UPDATE tasks SET status = 'done' WHERE id = (?)""", (task_id,)
        )
        conn.commit()
        if cursor.rowcount == 0:
            return f"Задача с ID {task_id} не найдена"
        return f"Задача {task_id} выполнена."