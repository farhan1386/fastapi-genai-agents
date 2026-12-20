"""Persistent Semantic Vector RAG using ChromaDB and Ollama embeddings."""

import os
import chromadb
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
)
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
CHAT_MODEL = os.getenv("CHAT_MODEL", "llama3.2")

# 1. Initialize persistent ChromaDB client (stores vectors on disk)
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="company_policies")

documents = [
    "Engineers receive 24 annual paid leaves and 10 sick leaves per calendar year.",
    "Hybrid work policy allows remote work every Wednesday and Friday.",
    "Production deployments are frozen after 4:00 PM on Fridays to ensure weekend stability.",
    "Our core AI stack uses Python, FastAPI, Pydantic, and OpenAI-compatible local models.",
    "Expense reimbursements for home-office equipment are capped at Rs 15,000 annually.",
]

def get_embedding(text: str) -> list[float]:
    return client.embeddings.create(model=EMBED_MODEL, input=text).data[0].embedding

# 2. Index documents once into ChromaDB
if collection.count() == 0:
    collection.add(
        ids=[f"doc_{i}" for i in range(len(documents))],
        documents=documents,
        embeddings=[get_embedding(doc) for doc in documents],
    )

def ask_chroma_rag(question: str, k: int = 2) -> str:
    results = collection.query(query_embeddings=[get_embedding(question)], n_results=k)
    retrieved_docs = results["documents"][0] if results["documents"] else []
    context = "\n- ".join(retrieved_docs)

    response = client.chat.completions.create(
        model=CHAT_MODEL,
        temperature=0.1,
        messages=[
            {"role": "system", "content": "Answer strictly using the provided Context."},
            {"role": "user", "content": f"Context:\n- {context}\n\nQuestion: {question}"},
        ],
    )
    return response.choices[0].message.content or ""

if __name__ == "__main__":
    print(ask_chroma_rag("What is the WFH policy and monitor reimbursement limit?"))
