"""Persistent SQLite conversation memory with a sliding context window."""

import os
import sqlite3
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
)
CHAT_MODEL = os.getenv("CHAT_MODEL", "llama3.2")

class SQLiteMemory:
    def __init__(self, db_path: str = "agent_memory.db") -> None:
        self.db_path = Path(db_path)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL
                )
                """
            )

    def add_message(self, session_id: str, role: str, content: str) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                (session_id, role, content),
            )

    def get_recent_messages(self, session_id: str, limit: int = 10) -> list[dict]:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT role, content FROM (
                    SELECT id, role, content FROM messages
                    WHERE session_id = ?
                    ORDER BY id DESC LIMIT ?
                ) ORDER BY id ASC
                """,
                (session_id, limit),
            ).fetchall()
        return [{"role": role, "content": content} for role, content in rows]

memory = SQLiteMemory()

def chat_with_memory(session_id: str, user_input: str) -> str:
    memory.add_message(session_id, "user", user_input)
    history = memory.get_recent_messages(session_id, limit=8)

    messages = [
        {"role": "system", "content": "You are a concise AI assistant with long-term memory."},
        *history,
    ]

    response = client.chat.completions.create(model=CHAT_MODEL, messages=messages, temperature=0.3)
    reply = response.choices[0].message.content or ""
    memory.add_message(session_id, "assistant", reply)
    return reply

if __name__ == "__main__":
    session = "farhan_session_1"

    print("--- Turn 1 ---")
    print("AI:", chat_with_memory(session, "Hi! I'm Farhan, a Senior Software Engineer in Makrana."))

    print("\n--- Turn 2 (Recalling stored SQLite facts) ---")
    print("AI:", chat_with_memory(session, "What is my role and which city am I based in?"))

    memory.db_path.unlink(missing_ok=True)