import os
from dotenv import find_dotenv, load_dotenv
from openai import OpenAI

load_dotenv(find_dotenv())

client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "ollama")
)

product = "Yeti Rambler 20oz Tumbler - Stainless steel, vacuum insulated, keeps drinks cold 24hrs or hot 12hrs"

response = client.embeddings.create(
    model=os.getenv("EMBED_MODEL", "nomic-embed-text"),
    input=product
)

embedding = response.data[0].embedding
print(f"Vector dimensions: {len(embedding)}")
print(f"First few values: {embedding[:5]}")
