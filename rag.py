from sentence_transformers import SentenceTransformer
import chromadb
from pypdf import PdfReader
import re
import os

embedding_model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
chroma_client = chromadb.Client()
collection = chroma_client.create_collection(
    name="pdf_knowledge",
    metadata={"hncw:space": "cosine"}
)

def load_pdf_to_db(file_path: str):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Файл {file_path} не найден")
    
    # Чтение PDF
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    text = text.replace("-\n", "")
    text = re.sub(r"\n\d+\n", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)

    # Chunking
    chunks = []
    start = 0
    chunk_size = 300
    ovelap = 50
    while start < len(text):
        end = start + chunk_size
        chunk = text[start: end]
        if end < len(text):
            last_space = chunk.rfind(" ")
            if last_space != -1:
                chunk = chunk[:last_space]
                end = start + last_space
        chunk = chunk.strip()
        if chunk:
            chunks.append(chunk)
        start = end - ovelap

    # Добавление в ChromaDB
    for i, chunk in enumerate(chunks):
        emb = embedding_model.encode(chunk).tolist()
        collection.add(
            ids=[f"Chunk_{i}"],
            embeddings=[emb],
            documents=[chunk]
        )
    print(f"✅ База знаний загружена: {len(chunks)} chunks") 
            

def search_knowledge_base(query: str):
    try:
        query_embedding = embedding_model.encode(query).tolist()
        result = collection.query(query_embeddings=[query_embedding], n_results=2)

        found_chunks = result["documents"][0]
        if not found_chunks:
            return "В базе знаний ничего не найдено"
        return "\n\n---\n\n".join(found_chunks)
    except Exception as e:
        return f"Ошибка {e}"