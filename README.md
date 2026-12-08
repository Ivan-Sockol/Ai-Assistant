# AI Assistant — RAG + агент с вызовом инструментов

AI-ассистент на FastAPI, который отвечает на вопросы по загруженному PDF (RAG),
ищет информацию в интернете, считает, запоминает факты и управляет списком задач
через **tool calling** (function calling) LLM.

## Возможности

- 📄 **RAG по документам**: загрузка PDF, чанкинг с перекрытием, эмбеддинги, векторный поиск
- 🤖 **Агентная логика**: LLM сам решает, какой инструмент вызвать (до 5 итераций)
- 🔧 **Инструменты**:
  - `calculate` — математические выражения
  - `search_internet` — актуальная информация из интернета
  - `search_knowledge_base` — поиск по загруженной документации (RAG)
  - `remember_fact` / `recall_facts` — долговременная память (факты)
  - `create_task` / `get_all_tasks` / `mark_task_done` — трекер задач
- 🌐 **REST API** на FastAPI с автодокументацией (Swagger)
- 💾 **SQLite** для задач и фактов


**Поток RAG:** PDF → извлечение текста (pypdf) → очистка → чанки (300 символов, overlap 50) →
эмбеддинги (`paraphrase-multilingual-MiniLM-L12-v2`) → Chroma → top-2 чанка по запросу.

**Агентный цикл:** запрос → LLM → если есть `tool_calls`, выполняем инструменты,
добавляем результаты в историю → снова LLM → ... → финальный ответ (не более 5 итераций).

## Стек

| Слой | Технологии |
|---|---|
| API | FastAPI, Uvicorn, Pydantic |
| LLM | Google Gemini (через OpenAI-compatible API) |
| RAG | sentence-transformers, ChromaDB, pypdf |
| Хранилище | SQLite (задачи, факты) |
| Язык | Python 3.11+ |

## Структура проекта
├── main.py # FastAPI-приложение, эндпоинт /ask, lifespan (init DB + RAG)

├── agent.py # агентный цикл, схемы инструментов, вызов LLM

├── tools.py # реализация инструментов (calculate, search, tasks, facts)

├── rag.py # загрузка PDF, чанкинг, эмбеддинги, поиск в Chroma

├── db.py # SQLite: инициализация и работа с задачами/фактами

├── document.pdf # тестовый документ для RAG

└── requirements.txt

## Установка и запуск

```bash
git clone https://github.com/Ivan-Sockol/Ai-Assistant.git
cd Ai-Assistant
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

Создай .env:
API_KEY=your_key_here
BASE_URL=https://...   # OpenAI-compatible endpoint

Запуск:
uvicorn main:app --reload
