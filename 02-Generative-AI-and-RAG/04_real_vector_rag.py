"""Semantic Vector RAG using dense embeddings and cosine similarity."""

import math
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
)
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
CHAT_MODEL = os.getenv("CHAT_MODEL", "llama3.2")

documents = [
    "Engineers receive 24 annual paid leaves and 10 sick leaves per calendar year.",
    "Hybrid work policy allows remote work every Wednesday and Friday.",
    "Production deployments are frozen after 4:00 PM on Fridays to ensure weekend stability.",
    "Our core AI stack uses Python, FastAPI, Pydantic, and OpenAI-compatible local models.",
    "Expense reimbursements for home-office equipment are capped at Rs 15,000 annually.",
]

def get_embedding(text: str) -> list[float]:
    return client.embeddings.create(model=EMBED_MODEL, input=text).data[0].embedding

def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    return dot_product / (norm_a * norm_b) if norm_a and norm_b else 0.0

vector_store = [{"text": doc, "vector": get_embedding(doc)} for doc in documents]

def retrieve_top_k(query: str, k: int = 2) -> list[str]:
    query_vec = get_embedding(query)
    scored = [(cosine_similarity(query_vec, item["vector"]), item["text"]) for item in vector_store]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [doc for _, doc in scored[:k]]

def ask_rag(question: str) -> str:
    context = "\n- ".join(retrieve_top_k(question, k=2))
    response = client.chat.completions.create(
        model=CHAT_MODEL,
        temperature=0.1,
        messages=[
            {"role": "system", "content": "Answer strictly using the provided Context. If unknown, say so."},
            {"role": "user", "content": f"Context:\n- {context}\n\nQuestion: {question}"},
        ],
    )
    return response.choices[0].message.content or ""

if __name__ == "__main__":
    print(ask_rag("What is the WFH policy and how much can I claim for a monitor?"))
