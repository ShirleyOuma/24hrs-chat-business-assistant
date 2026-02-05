import os
import json
import hashlib
from pathlib import Path
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

BUSINESS_JSON_PATH = "knowledge/business_data.json"
VECTOR_STORE_PATH = "knowledge/embeddings/vector_store"

class RAGEngineIncremental:
    def __init__(self):
        os.makedirs(VECTOR_STORE_PATH, exist_ok=True)
        self.embeddings = OpenAIEmbeddings()
        self.db = None
        self.indexed_hashes = set()  # track already indexed docs
        self._load_index()

    def flatten_json(self, data, prefix=""):
        """Recursively flatten JSON into text strings"""
        docs = []
        if isinstance(data, dict):
            for k, v in data.items():
                docs.extend(self.flatten_json(v, prefix=f"{prefix}{k}: "))
        elif isinstance(data, list):
            for i, item in enumerate(data):
                docs.extend(self.flatten_json(item, prefix=f"{prefix}[{i}] "))
        else:
            docs.append(f"{prefix}{data}")
        return docs

    def hash_doc(self, text: str) -> str:
        """Generate a hash for a doc to track duplicates"""
        return hashlib.md5(text.encode("utf-8")).hexdigest()

    def _load_index(self):
        """Load FAISS index if exists, else create empty"""
        index_file = Path(VECTOR_STORE_PATH) / "index.faiss"
        if index_file.exists():
            print("[RAGEngine] Loading existing FAISS index...")
            self.db = FAISS.load_local(
                folder_path=VECTOR_STORE_PATH,
                embeddings=self.embeddings,
                allow_dangerous_deserialization=True
            )
            # Build hash set of existing docs
            self.indexed_hashes = {self.hash_doc(d.page_content) for d in self.db.docstore._dict.values()}
        else:
            print("[RAGEngine] Creating new FAISS index...")
            self.db = FAISS.from_texts([], embedding=self.embeddings)
            self.indexed_hashes = set()

    def update_index_from_json(self):
        """Incrementally add new docs from JSON"""
        if not Path(BUSINESS_JSON_PATH).exists():
            raise FileNotFoundError(f"{BUSINESS_JSON_PATH} not found!")

        with open(BUSINESS_JSON_PATH, "r", encoding="utf-8") as f:
            business_json = json.load(f)

        docs = self.flatten_json(business_json)
        new_docs = []

        # Only add docs that are not already indexed
        for doc in docs:
            doc_hash = self.hash_doc(doc)
            if doc_hash not in self.indexed_hashes:
                new_docs.append(doc)
                self.indexed_hashes.add(doc_hash)

        if new_docs:
            print(f"[RAGEngine] Adding {len(new_docs)} new docs to FAISS index...")
            self.db.add_texts(new_docs)
            self.db.save_local(VECTOR_STORE_PATH)
        else:
            print("[RAGEngine] No new docs to add.")

    def retrieve(self, query: str, k: int = 3) -> str:
        """Retrieve top-k relevant documents"""
        # Incrementally update index before each query
        self.update_index_from_json()
        docs = self.db.similarity_search(query, k=k)
        return "\n".join([d.page_content for d in docs])
