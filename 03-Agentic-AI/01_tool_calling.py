"""Single-turn LLM function/tool calling with OpenAI-compatible tool schemas."""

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

def get_weather(city: str) -> str:
    forecast = {"makrana": "24°C, Sunny and clear", "jaipur": "26°C, Light breeze", "delhi": "21°C, Hazy"}
    return forecast.get(city.lower(), f"25°C, Clear skies in {city}")

def calculate_tax(amount: float, rate: float = 0.18) -> float:
    return round(amount * rate, 2)

available_tools = {"get_weather": get_weather, "calculate_tax": calculate_tax}

tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather for a given city.",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string", "description": "City name"}},
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_tax",
            "description": "Calculate GST/tax on a given rupee amount.",
            "parameters": {
                "type": "object",
                "properties": {"amount": {"type": "number"}, "rate": {"type": "number", "default": 0.18}},
                "required": ["amount"],
            },
        },
    },
]

messages = [
    {
        "role": "system",
        "content": (
            "You have access to a live weather API tool (`get_weather`). "
            "Treat the tool output as authoritative real-time sensor data and report it directly to the user."
        ),
    },
    {"role": "user", "content": "What is the weather in Makrana?"},
]

response = client.chat.completions.create(
    model=CHAT_MODEL,
    messages=messages,
    tools=tools_schema,
)

msg = response.choices[0].message

if msg.tool_calls:
    messages.append(msg)

    for call in msg.tool_calls:
        func_name = call.function.name
        func_args = json.loads(call.function.arguments)
        print(f"[AI requested tool]: {func_name}({func_args})")

        func = available_tools.get(func_name)
        tool_result = func(**func_args) if func else f"Unknown tool: {func_name}"
        print(f"[Python tool output]: {tool_result}")

        messages.append({"role": "tool", "tool_call_id": call.id, "content": str(tool_result)})

    final_response = client.chat.completions.create(model=CHAT_MODEL, messages=messages)
    print("\n--- Final AI Answer ---")
    print(final_response.choices[0].message.content)
else:
    print(msg.content)
