import os
from dotenv import find_dotenv, load_dotenv
from langchain.agents import create_agent
from langchain_core.tools import Tool
from langchain_openai import ChatOpenAI

load_dotenv(find_dotenv())

def search_products(query: str) -> str:
    return "1. ProBook Creator 16 ($1,399) - 32GB RAM, RTX 4060\n2. UltraSlim Studio 14 ($1,450) - 16GB RAM, RTX 4050"

def check_inventory(product_name: str) -> str:
    return f"{product_name}: In stock (Ships in 1-2 business days)"

def compare_products(product_names: str) -> str:
    return "ProBook Creator 16 offers double the RAM and a faster GPU for $51 less."

def get_reviews(product_name: str) -> str:
    return f"{product_name}: 4.8/5 stars (240 reviews)"

tools = [
    Tool(name="product_search", func=search_products, description="Search for products by description, category, or attributes"),
    Tool(name="check_inventory", func=check_inventory, description="Check if a product is in stock and estimated delivery"),
    Tool(name="compare_products", func=compare_products, description="Compare features and prices of multiple products"),
    Tool(name="get_reviews", func=get_reviews, description="Get customer reviews and ratings for a product")
]

llm = ChatOpenAI(
    model=os.getenv("CHAT_MODEL", "llama3.2"),
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
    temperature=0
)

# Modern LangChain 1.x agent
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt="You are a helpful e-commerce shopping assistant."
)

response = agent.invoke({
    "messages": [
        {"role": "user", "content": "I'm looking for a laptop for video editing under $1500. What's the best option that's in stock?"}
    ]
})

print("\nFinal Answer:\n", response["messages"][-1].content)
