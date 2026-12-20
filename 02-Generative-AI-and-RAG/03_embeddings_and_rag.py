"""Conversational RAG using in-memory keyword retrieval and chat history."""

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
)
CHAT_MODEL = os.getenv("CHAT_MODEL", "llama3.2")

knowledge_base = [
    "Leave Policy: Employees get 24 paid leaves per year and 10 sick leaves.",
    "Remote Work: Engineers can work remotely on Wednesdays and Fridays.",
    "Deployment Rule: Never deploy to production on Friday after 4:00 PM.",
    "Tech Stack: Our backend uses Python 3.13, FastAPI, PostgreSQL, and Ollama.",
]

chat_history = [
    {
        "role": "system",
        "content": "You are an internal company assistant. Answer strictly using the provided Context.",
    }
]

def search_docs(query: str) -> str:
    query_words = {w for w in query.lower().split() if len(w) > 3}
    matches = [doc for doc in knowledge_base if any(w in doc.lower() for w in query_words)]
    return "\n".join(matches) if matches else "No matching company policy found."

def ask_with_memory(user_question: str) -> str:
    context = search_docs(user_question)
    chat_history.append({"role": "user", "content": f"Context:\n{context}\n\nQuestion: {user_question}"})

    response = client.chat.completions.create(model=CHAT_MODEL, messages=chat_history)
    reply = response.choices[0].message.content or ""

    chat_history.append({"role": "assistant", "content": reply})
    return reply

if __name__ == "__main__":
    print("AI:", ask_with_memory("How many paid leaves do employees get?"))
    print("AI:", ask_with_memory("What about sick leaves and remote work days?"))
