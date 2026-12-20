"""LLM chat completions with system/user roles (Ollama default, OpenAI-compatible)."""

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
)
CHAT_MODEL = os.getenv("CHAT_MODEL", "llama3.2")

messages = [
    {"role": "system", "content": "You are a helpful Python tutor. Keep answers short and clear."},
    {"role": "user", "content": "How do I read a file safely in Python?"},
]

response = client.chat.completions.create(
    model=CHAT_MODEL,
    messages=messages,
    temperature=0.2,
)

print(response.choices[0].message.content)