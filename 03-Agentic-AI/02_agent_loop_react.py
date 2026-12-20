"""Autonomous multi-step ReAct agent loop (Think -> Act -> Observe) with error recovery."""

import json
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
)
CHAT_MODEL = os.getenv("CHAT_MODEL", "llama3.2")

def get_product_price(product_name: str) -> float:
    catalog = {"laptop": 60000.0, "keyboard": 2500.0, "mouse": 1200.0}
    return catalog.get(product_name.lower(), 0.0)

def calculate_gst(amount: float, gst_percent: float = 18.0) -> float:
    return round(float(amount) * (float(gst_percent) / 100), 2)

tools_map = {"get_product_price": get_product_price, "calculate_gst": calculate_gst}

tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "get_product_price",
            "description": "Get the base price in INR for a given product.",
            "parameters": {
                "type": "object",
                "properties": {"product_name": {"type": "string"}},
                "required": ["product_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_gst",
            "description": "Calculate the GST tax amount in INR from a numeric base amount.",
            "parameters": {
                "type": "object",
                "properties": {"amount": {"type": "number"}, "gst_percent": {"type": "number", "default": 18.0}},
                "required": ["amount"],
            },
        },
    },
]

def run_agent(user_prompt: str, max_steps: int = 5) -> str:
    messages = [
        {
            "role": "system",
            "content": (
                "You are a shopping assistant. Call ONE tool at a time. "
                "First get the numeric product price, wait for the result, then calculate GST."
            ),
        },
        {"role": "user", "content": user_prompt},
    ]

    for step in range(1, max_steps + 1):
        print(f"\n--- Agent Step {step} ---")
        response = client.chat.completions.create(model=CHAT_MODEL, messages=messages, tools=tools_schema)
        msg = response.choices[0].message
        messages.append(msg)

        if not msg.tool_calls:
            return msg.content or ""

        for call in msg.tool_calls:
            name = call.function.name
            args = json.loads(call.function.arguments)
            print(f"  [Act] Calling {name}({args})")

            try:
                func = tools_map.get(name)
                if not func:
                    raise ValueError(f"Tool '{name}' does not exist.")
                result = func(**args)
            except Exception as err:
                result = f"Tool Error: {err}. Please fix the arguments and try again."

            print(f"  [Observe] Result: {result}")
            messages.append({"role": "tool", "tool_call_id": call.id, "content": str(result)})

    return "Agent stopped: reached maximum steps."

if __name__ == "__main__":
    question = "What is the base price of a Laptop and how much 18% GST will be added to it?"
    answer = run_agent(question)
    print("\n=== Final Agent Answer ===")
    print(answer)
