from fastapi import FastAPI
from contextlib import asynccontextmanager
from pydantic import BaseModel, Field
from pathlib import Path

from agent import run_agent
from db import init_db
from rag import load_pdf_to_db

BASE_DIR = Path(__file__).resolve().parent

pdf_path = BASE_DIR / "document.pdf"

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Запуск приложения...")
    # 1. Инициализация базы данных (SQLite)
    init_db()
    print("✅ База данных SQLite готова.")

    # 2. Подготовка RAG (ChromaDB)
    try:
        load_pdf_to_db(str(pdf_path))
        print("✅ PDF загружен в ChromaDB.")
    except FileNotFoundError:
        print("⚠️ Внимание: document.pdf не найден. RAG будет недоступен.")

    yield

    print("🛑 Остановка приложения...")

app = FastAPI(title="AI-Assistant", lifespan=lifespan)

class AskAgent(BaseModel):
    question: str = Field(..., min_length=5)

class AnswerAgent(BaseModel):
    answer:str

@app.post("/ask", response_model=AnswerAgent)
async def ask_agent(request: AskAgent):
    print(f"👤 Вопрос: {request.question}")

    result = await run_agent(request.question)

    return AnswerAgent(answer=result)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000)
