import faiss
import glob
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

def ingest_docs():
    docs = []
    for file in glob.glob("knowledge/base/*.md"):
        with open(file, "r", encoding="utf-8") as f:
            docs.append(f.read())

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=80
    )

    chunks = splitter.create_documents(docs)

    embeddings = OpenAIEmbeddings()
    db = FAISS.from_documents(chunks, embeddings)
    db.save_local("knowledge/embeddings/vector_store")

if __name__ == "__main__":
    ingest_docs()
