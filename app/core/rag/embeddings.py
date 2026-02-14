from sentence_transformers import SentenceTransformer
import numpy as np


class LocalEmbeddings:
    """
    Local embeddings using sentence-transformers.
    Uses multilingual model to support English, Swahili, French, Arabic, Spanish.
    FAISS-compatible.
    """

    def __init__(self, model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"):
        self.model = SentenceTransformer(model_name)

    def embed_query(self, text: str):
        """Embed a single query string."""
        return self.model.encode(text, convert_to_numpy=True)

    def embed_documents(self, texts):
        """Embed a list of documents."""
        return np.array(self.model.encode(texts, convert_to_numpy=True))

    def __call__(self, text):
        """Make callable for FAISS."""
        return self.embed_query(text)


local_embeddings = LocalEmbeddings()