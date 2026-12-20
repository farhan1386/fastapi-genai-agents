import os
import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv

load_dotenv()

client = chromadb.PersistentClient(path="./chroma_db")

# Point Chroma's OpenAIEmbeddingFunction to your local Ollama server
openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
    api_base=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"),
    model_name=os.getenv("EMBED_MODEL", "nomic-embed-text")
)

collection = client.get_or_create_collection(
    name="products",
    embedding_function=openai_ef,
    metadata={"hnsw:space": "cosine"}
)

collection.upsert(
    ids=["prod_001", "prod_002", "prod_003"],
    documents=[
        "Yeti Rambler 20oz: Stainless steel vacuum insulated tumbler",
        "Hydro Flask 32oz: Wide mouth water bottle, double-wall insulation",
        "Stanley Quencher 40oz: Insulated tumbler with handle and straw"
    ],
    metadatas=[
        {"category": "drinkware", "price": 35.00},
        {"category": "drinkware", "price": 44.95},
        {"category": "drinkware", "price": 45.00}
    ]
)

results = collection.query(
    query_texts=["travel coffee mug"],
    n_results=3
)

print("Top search matches:", results["documents"][0])
