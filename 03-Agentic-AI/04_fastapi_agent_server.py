"""Production Agentic AI server with FastAPI, Pydantic, and OpenAI/Ollama tool calling.

Run:  Click Run (▶) or `py -m fastapi dev 07-Agentic-AI/04_fastapi_agent_server.py --port 8002`
Docs: http://127.0.0
"""

import json
import os
from dotenv import load_dotenv
from fastapi import FastAPI
from openai import OpenAI
from pydantic import BaseModel, Field

load_dotenv()

client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
)
CHAT_MODEL = os.getenv("CHAT_MODEL", "llama3.2")

app = FastAPI(title="Flexible Agent API", version="1.0.0")

class AgentRequest(BaseModel):
    prompt: str = Field(min_length=2, examples=["Check order ORD-101 status"])

class AgentResponse(BaseModel):
    prompt: str
    tools_used: list[str]
    answer: str

def check_order_status(order_id: str) -> str:
    orders = {
        "ORD-101": "Shipped via BlueDart — Arriving tomorrow by 5 PM.",
        "ORD-102": "Processing in warehouse — Ready for dispatch.",
    }
    return orders.get(order_id.upper(), f"Order '{order_id}' was not found.")

tools_map = {"check_order_status": check_order_status}

tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "check_order_status",
            "description": "Look up the shipping status for a given order ID like ORD-101.",
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "string"}},
                "required": ["order_id"],
            },
        },
    }
]

@app.post("/agent/ask", response_model=AgentResponse)
def ask_agent(request: AgentRequest) -> AgentResponse:
    messages = [
        {
            "role": "system",
            "content": "You are a helpful support agent. Always answer using the exact data returned by your tools.",
        },
        {"role": "user", "content": request.prompt},
    ]

    response = client.chat.completions.create(model=CHAT_MODEL, messages=messages, tools=tools_schema)
    msg = response.choices[0].message
    tools_used: list[str] = []

    if msg.tool_calls:
        messages.append(msg)

        for call in msg.tool_calls:
            func_name = call.function.name
            args = json.loads(call.function.arguments)
            tools_used.append(func_name)

            func = tools_map.get(func_name)
            tool_result = func(**args) if func else f"Unknown tool: {func_name}"
            messages.append({"role": "tool", "tool_call_id": call.id, "content": str(tool_result)})

        final_res = client.chat.completions.create(model=CHAT_MODEL, messages=messages)
        final_answer = final_res.choices[0].message.content or ""
    else:
        final_answer = msg.content or ""

    return AgentResponse(prompt=request.prompt, tools_used=tools_used, answer=final_answer)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8002)