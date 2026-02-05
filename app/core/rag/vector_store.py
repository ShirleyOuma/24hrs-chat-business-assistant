import faiss
import numpy as np

class FaissStore:
    def __init__(self, dim: int):
        self.index = faiss.IndexFlatL2(dim)
        self.documents = []

    def add(self, embeddings, docs):
        self.index.add(np.array(embeddings))
        self.documents.extend(docs)

    def search(self, query_embedding, top_k=3):
        distances, indices = self.index.search(
            np.array([query_embedding]), top_k
        )
        return [self.documents[i] for i in indices[0]]

# ✅ CREATE THE STORE INSTANCE
store = FaissStore(dim=384)  # dim must match your embedding model
