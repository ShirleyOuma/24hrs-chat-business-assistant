import os
import json
import shutil
from pathlib import Path

from langchain.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter

# -------------------------
# Config
# -------------------------
MODEL_NAME = os.getenv("MODEL_NAME", "sentence-transformers/all-MiniLM-L6-v2")
BUSINESS_JSON_PATH = Path(os.getenv("BUSINESS_JSON_PATH"))
VECTOR_STORE_PATH = Path(os.getenv("VECTOR_STORE_PATH"))

VECTOR_STORE_PATH.mkdir(parents=True, exist_ok=True)

# -------------------------
# Embeddings (LangChain-managed)
# -------------------------
embeddings = SentenceTransformerEmbeddings(
    model_name=MODEL_NAME
)

# -------------------------
# Helpers
# -------------------------
def flatten_json(data, prefix=""):
    texts = []
    if isinstance(data, dict):
        for k, v in data.items():
            texts.extend(flatten_json(v, f"{prefix}{k}: "))
    elif isinstance(data, list):
        for i, item in enumerate(data):
            texts.extend(flatten_json(item, f"{prefix}[{i}] "))
    else:
        texts.append(f"{prefix}{data}")
    return texts


def build_index():
    with open(BUSINESS_JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    flat_texts = flatten_json(data)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    docs = splitter.split_text("\n".join(flat_texts))

    db = FAISS.from_texts(docs, embeddings)
    db.save_local(VECTOR_STORE_PATH)
    return db


# -------------------------
# Load or rebuild FAISS
# -------------------------
try:
    if (VECTOR_STORE_PATH / "index.faiss").exists():
        db = FAISS.load_local(
            VECTOR_STORE_PATH,
            embeddings,
            allow_dangerous_deserialization=True,
        )

        # 🔥 dimension sanity check
        _ = db.similarity_search("health check", k=1)
    else:
        db = build_index()

except Exception as e:
    print("[RAG] Rebuilding FAISS index:", e)
    shutil.rmtree(VECTOR_STORE_PATH, ignore_errors=True)
    VECTOR_STORE_PATH.mkdir(parents=True, exist_ok=True)
    db = build_index()
