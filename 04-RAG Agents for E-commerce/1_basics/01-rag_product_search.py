import os
from dotenv import find_dotenv, load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

load_dotenv(find_dotenv())

# 1. Initialize local Ollama embeddings (disable client-side tokenization for Ollama)
embeddings = OpenAIEmbeddings(
    model=os.getenv("EMBED_MODEL", "nomic-embed-text"),
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
    check_embedding_ctx_length=False,
)

# 2. Sample e-commerce product catalog
sample_boots = [
    Document(
        page_content="TrailGuard Gore-Tex Hiking Boots - $129. Fully waterproof membrane, Vibram rubber outsole, lightweight ankle support.",
        metadata={"name": "TrailGuard Gore-Tex", "price": 129, "waterproof": True},
    ),
    Document(
        page_content="SummitPro Leather Trekker - $145. Waterproof full-grain leather, insulated lining, rugged grip for wet rocky trails.",
        metadata={"name": "SummitPro Leather Trekker", "price": 145, "waterproof": True},
    ),
    Document(
        page_content="AlpinePeak Expedition Boot - $210. Heavy-duty waterproof mountaineering boot, stiff sole for snow and ice.",
        metadata={"name": "AlpinePeak Expedition", "price": 210, "waterproof": True},
    ),
    Document(
        page_content="BreezeWalk Mesh Trail Shoe - $85. Breathable mesh summer hiker, ultra-lightweight, NOT waterproof.",
        metadata={"name": "BreezeWalk Mesh", "price": 85, "waterproof": False},
    ),
]

# Create/load local Chroma vector store
vector_store = Chroma.from_documents(
    documents=sample_boots,
    embedding=embeddings,
    collection_name="hiking_boots",
    persist_directory="./chroma_boots_db",
)

# 3. User asks a question
query = "waterproof hiking boots under $150"

# 4. Retrieve relevant products from vector database
retriever = vector_store.as_retriever(search_kwargs={"k": 3})
relevant_products = retriever.invoke(query)

# Format retrieved documents cleanly
context = "\n".join([f"- {doc.page_content}" for doc in relevant_products])

# 5. Generate response with context using local Ollama LLM
llm = ChatOpenAI(
    model=os.getenv("CHAT_MODEL", "llama3.2"),
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
    temperature=0.2,
)

response = llm.invoke(f"""
Based on these products:
{context}

Answer the customer's question: {query}
Recommend only the best options that fit all requirements (including budget) and explain why.
""")

print("\nCustomer Recommendation:\n")
print(response.content)
