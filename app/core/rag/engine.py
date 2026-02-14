# app/core/rag/engine.py
import os
import json
from pathlib import Path
from langchain_community.vectorstores import FAISS
from app.core.rag.embeddings import local_embeddings 
from app.core.settings import settings

BUSINESS_JSON_PATH = os.getenv("BUSINESS_JSON_PATH")
VECTOR_STORE_PATH = os.getenv("VECTOR_STORE_PATH") 

class RAGEngine:
    def __init__(self):
        os.makedirs(VECTOR_STORE_PATH, exist_ok=True)
        self.embeddings = local_embeddings
        self.db = None
        self._json_mtime = None
        self.load_or_create_index()

    def flatten_json(self, data, path=""):
        docs = []
        if isinstance(data, dict):
            for k, v in data.items():
                docs.extend(self.flatten_json(v, f"{path}{k} → "))
        elif isinstance(data, list):
            for i, item in enumerate(data):
                docs.extend(self.flatten_json(item, f"{path}{i} → "))
        else:
            docs.append(f"{path}{data}")
        return docs

    def load_or_create_index(self):
        print(f"[BUSINESS_JSON_PATH] {BUSINESS_JSON_PATH}")
        json_path = Path(BUSINESS_JSON_PATH)
        if not json_path.exists():
            raise FileNotFoundError(f"{BUSINESS_JSON_PATH} not found")

        mtime = json_path.stat().st_mtime
        index_dir = Path(VECTOR_STORE_PATH)

        if self.db is not None and mtime == self._json_mtime:
            return

        self._json_mtime = mtime

        if (index_dir / "index.faiss").exists():
            print("[RAG] Loading FAISS index")
            self.db = FAISS.load_local(
                VECTOR_STORE_PATH,
                embeddings=self.embeddings,
                allow_dangerous_deserialization=True
            )
            return

        print("[RAG] Creating FAISS index")
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        docs = self.flatten_json(data)
        self.db = FAISS.from_texts(docs, self.embeddings)
        self.db.save_local(VECTOR_STORE_PATH)

    def retrieve(self, query: str, k: int = 3) -> str:
        print(f"[QUERY] {query}")
        self.load_or_create_index()
        results = self.db.similarity_search(query, k=k)
        return "\n".join(d.page_content for d in results)
