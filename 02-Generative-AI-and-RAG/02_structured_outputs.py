"""Structured LLM outputs validated strictly against a Pydantic schema."""

import os
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field

load_dotenv()

client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
)
CHAT_MODEL = os.getenv("CHAT_MODEL", "llama3.2")

class TicketAnalysis(BaseModel):
    category: str = Field(description="Billing, Technical, or General")
    urgency: str = Field(description="Low, Medium, or High")
    summary: str
    requires_human: bool

customer_msg = "Our production API is returning 500 errors after deployment!"

completion = client.beta.chat.completions.parse(
    model=CHAT_MODEL,
    messages=[{"role": "user", "content": f"Analyze this support ticket: {customer_msg}"}],
    response_format=TicketAnalysis,
    temperature=0.0,
)

analysis = completion.choices[0].message.parsed
print(analysis.model_dump_json(indent=2))
