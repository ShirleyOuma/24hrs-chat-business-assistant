from sentence_transformers import SentenceTransformer

class Embeddings:
    """
    Wrapper to mimic the interface expected by FAISS/VectorStore
    """
    def __init__(self):
        
        self.MODEL_NAME = "all-MiniLM-L6-v2"
        
        self.MODEL_MM_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        

    def embed(texts: list[str]) -> list[list[float]]:
        model = SentenceTransformer(self.MODEL_MM_NAME)
        return model.encode(texts, convert_to_numpy=True)
        
    def embed_query(self, text: str):
        embed_model = SentenceTransformer(self.MODEL_NAME)
        return embed_model.encode(text)

    def embed_documents(self, docs: list):
        embed_model = SentenceTransformer(self.MODEL_NAME)
        return embed_model.encode(docs)
        
    def __call__(self, text):
        return self.embed_query(text)


# app/core/rag/embeddings.py
from sentence_transformers import SentenceTransformer
import numpy as np

class LocalEmbeddings:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Local embeddings using sentence-transformers.
        FAISS-compatible by being callable.
        """
        self.model = SentenceTransformer(model_name)

    def embed_query(self, text: str):
        """Embed a single query string."""
        return self.model.encode(text, convert_to_numpy=True)

    def embed_documents(self, texts):
        """Embed a list of documents."""
        return np.array(self.model.encode(texts, convert_to_numpy=True))

    def __call__(self, text):
        """Make the object callable for FAISS."""
        return self.embed_query(text)

local_embeddings = LocalEmbeddings()

_embeddings = Embeddings()
