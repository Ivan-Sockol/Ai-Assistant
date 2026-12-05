import os
from ddgs import DDGS

from db import add_task, get_all_tasks, complete_task

def calculate(expression: str):
    try:
        allowed_ops = {"__builtins__": None}
        result = eval(expression, allowed_ops)
        return f"Результат {result}"
    except Exception as e:
        return f"Ошибка вычисления {e}"

MEMORY_FILE = "final_project/memory.txt"

def remember_fact(fact: str):
    with open(MEMORY_FILE, "a", encoding="utf-8") as f:
        f.write(fact + "\n")
    return f"Факт сохранен {fact}"

def recall_facts():
    if not os.path.exists(MEMORY_FILE):
        return "Память пуста"
    with open(MEMORY_FILE, 'r', encoding="utf-8") as f:
        facts = f.read().strip()
        return facts if facts else "Память пуста"

def search_internet(quesry: str):
    try:
        results = DDGS().text(quesry, max_results=3)
        if not results:
            return f"Ничего не найдено в интернете"
        output = ""
        for result in results:
            output += f"Заголовок: {result["title"]}\n"
            output += f"Описание: {result["body"]}\n\n"
        return output.strip()
    except Exception as e:
        return f"Ошибка поиска в интернете {e}"


def create_task(title: str):
    return add_task(title)

def list_tasks():
    return get_all_tasks()

def mark_task_done(task_id: int):
    return complete_task(task_id)