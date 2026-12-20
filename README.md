# FastAPI, Generative AI & Agents (`fastapi-genai-agents`)

A structured, production-focused repository covering **FastAPI** backends, **LLM & Generative AI**, **Semantic Search & RAG**, **Vector Databases (ChromaDB)**, **LangChain / LangGraph** orchestration, and real-world **E-Commerce AI Agents**.

## Project Structure

```text
fastapi-genai-agents/
Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ 01-FastAPI/                 # Routing, Pydantic models, CRUD API, Depends(), auth, SSE streaming
Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ 02-Generative-AI-and-RAG/   # Prompts, structured outputs, memory RAG, vector embeddings, ChromaDB, LangChain
Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ 03-Agentic-AI/              # Tool calling, ReAct loops, SQLite memory, FastAPI agent, LangGraph
Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ 04-Ecommerce-RAG-Agents/    # Product catalog embeddings, hybrid search, Q&A/policy & order/comparison agents
Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ .env.example                # Environment variable template for Local Ollama & OpenAI-compatible APIs
Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ .gitignore                  # Excludes .env, .venv, *.db, chroma_db/, and __pycache__ from Git
Ã¢â€Å“Ã¢â€â‚¬Ã¢â€â‚¬ requirements.txt            # Third-party dependencies
Ã¢â€â€Ã¢â€â‚¬Ã¢â€â‚¬ README.md                   # Complete architecture guide & progress tracker
```

---

## Project Setup & Installation

### 1. Clone the Repository
```powershell
git clone https://github.com/farhan1386/fastapi-genai-agents.git
cd fastapi-genai-agents
```

### 2. Create & Activate Virtual Environment (`.venv`)
```powershell
# Create virtual environment
py -m venv .venv

# Allow local script execution (Windows PowerShell, run once if blocked)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Activate virtual environment
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment Variables (`.env`)
Copy `.env.example` to `.env` in the project root:
```powershell
copy .env.example .env
```

Default `.env` values for **Local Ollama** (or update `OPENAI_BASE_URL` and `OPENAI_API_KEY` for OpenAI/Groq/OpenRouter):
```env
OPENAI_BASE_URL=http://localhost:11434/v1
OPENAI_API_KEY=ollama
CHAT_MODEL=llama3.2
EMBED_MODEL=nomic-embed-text
```

### 5. Pull Required Ollama Models
```powershell
ollama pull llama3.2
ollama pull nomic-embed-text
```

### 6. Run Scripts & FastAPI Servers
```powershell
# Run standalone RAG & Agent scripts
python 02-Generative-AI-and-RAG/05_vector_database_chroma.py
python 03-Agentic-AI/05_langgraph_agent.py

# Start FastAPI servers (Swagger UI available at http://127.0.0)
uvicorn 01-FastAPI.01_routing_and_params:app --reload
uvicorn 03-Agentic-AI.04_fastapi_agent_server:app --reload
```

---

## 01-FastAPI (Modern Web APIs)

- [x] `01_routing_and_params.py`
- [x] `02_pydantic_models.py`
- [x] `03_crud_api.py`
- [x] `04_async_and_dependencies.py`
- [x] `05_auth_and_error_handling.py`
- [x] `06_streaming_responses.py`
- [x] `07_companies_directory_api.py`

### 1. Routing, Pydantic Models & CRUD (`01_routing_and_params.py` Ã¢â‚¬â€œ `03_crud_api.py`, `07_companies_directory_api.py`)
* **Definition:** FastAPI builds high-performance REST APIs with automatic OpenAPI/Swagger documentation (`/docs`) powered by Python type hints and Pydantic v2.
* **Explanation:** Separate input schemas (`UserCreate`) from output schemas (`UserResponse`) via `response_model` to prevent sensitive fields (like passwords) from leaking in API responses, and use `Query()` parameters for filtering collections.
* **Syntax Example:**
```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Item(BaseModel):
    name: str

@app.post("/items", status_code=201)
def create_item(item: Item) -> Item:
    return item
```

### 2. Dependencies, Auth & Token Streaming (`04_async_and_dependencies.py` Ã¢â‚¬â€œ `06_streaming_responses.py`)
* **Definition:** `Depends()` injects reusable logic (pagination, API key verification) into routes, while `StreamingResponse` yields tokens incrementally for real-time AI chat UIs.
* **Explanation:** Pair `Annotated[dict, Depends(...)]` with `async def` routes and Server-Sent Events (`text/event-stream`) for production AI backends.
* **Syntax Example:**
```python
from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse

app = FastAPI()

def verify_api_key(x_api_key: Annotated[str, Header()]):
    if x_api_key != "secret-key":
        raise HTTPException(status_code=401, detail="Invalid API Key")

@app.get("/stream", dependencies=[Depends(verify_api_key)])
async def stream_tokens():
    async def token_generator():
        for word in ["Hello", " ", "from", " ", "FastAPI!"]:
            yield f"data: {word}\n\n"
    return StreamingResponse(token_generator(), media_type="text/event-stream")
```
---

## 02-Generative-AI-and-RAG (LLMs, Vector Databases & LangChain)

- [x] `01_llm_basics_and_prompts.py`
- [x] `02_structured_outputs.py`
- [x] `03_embeddings_and_rag.py`
- [x] `04_real_vector_rag.py`
- [x] `05_vector_database_chroma.py`
- [x] `06_langchain_rag_and_agents.py`

### 1. Prompts & Strict Structured Outputs (`01_llm_basics_and_prompts.py`, `02_structured_outputs.py`)
* **Definition:** Prompts guide LLM behavior via `system` and `user` roles, while Structured Outputs force the model to return JSON strictly validated against a Pydantic `BaseModel`.
* **Explanation:** Using `client.beta.chat.completions.parse(..., response_format=Schema)` eliminates brittle regex parsing and guarantees strongly typed responses.
* **Syntax Example:**
```python
from openai import OpenAI
from pydantic import BaseModel

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

class SkillExtraction(BaseModel):
    name: str
    skills: list[str]

completion = client.beta.chat.completions.parse(
    model="llama3.2",
    messages=[{"role": "user", "content": "Farhan knows Python, FastAPI, and RAG."}],
    response_format=SkillExtraction,
)
print(completion.choices[0].message.parsed)
```

### 2. Semantic Search, ChromaDB & LangChain LCEL (`03_embeddings_and_rag.py` Ã¢â‚¬â€œ `06_langchain_rag_and_agents.py`)
* **Definition:** RAG retrieves relevant context from private documents using dense embeddings and vector databases (`ChromaDB`) before generating grounded answers, orchestrated via LangChain Expression Language (LCEL).
* **Explanation:** Progresses from manual cosine similarity (`04_real_vector_rag.py`) to persistent disk-backed vector collections (`chromadb.PersistentClient`) and composable LangChain retriever chains.
* **Syntax Example:**
```python
import chromadb

chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="company_policies")
results = collection.query(query_embeddings=[query_vec], n_results=2)
```

---

## 03-Agentic-AI (Autonomous Tool-Using Systems & LangGraph)

- [x] `01_tool_calling.py`
- [x] `02_agent_loop_react.py`
- [x] `03_agent_memory.py`
- [x] `04_fastapi_agent_server.py`
- [x] `05_langgraph_agent.py`

### 1. Function Calling & ReAct Agent Loops (`01_tool_calling.py`, `02_agent_loop_react.py`)
* **Definition:** Tool calling lets an LLM invoke external Python functions/APIs, while a **ReAct (Think Ã¢â€ â€™ Act Ã¢â€ â€™ Observe)** loop enables multi-step planning and self-correction when errors occur.
* **Explanation:** Tool outputs and caught exceptions are appended back into `messages` with `role="tool"`, allowing the agent to reason iteratively until it reaches a final answer.

### 2. Persistent Memory, FastAPI Serving & LangGraph (`03_agent_memory.py` Ã¢â‚¬â€œ `05_langgraph_agent.py`)
* **Definition:** Persistent memory preserves multi-turn state across sessions (via SQLite or LangGraph `MemorySaver`), while `create_react_agent` builds stateful, graph-driven agent workflows.
* **Explanation:** Combines thread-scoped checkpointing (`thread_id`) with validated FastAPI endpoints to turn local agents into production microservices.
* **Syntax Example:**
```python
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent

agent = create_react_agent(model=llm, tools=[get_leave_balance], checkpointer=MemorySaver())
result = agent.invoke(
    {"messages": [("user", "Check leave balance for EMP101")]},
    config={"configurable": {"thread_id": "session-01"}},
)
```

---

## 04-Ecommerce-RAG-Agents (Domain Capstone)

- [ ] `01_product_catalog_embeddings.py` Ã¢â‚¬â€ Indexing product catalogs (titles, descriptions, prices, categories) into ChromaDB
- [ ] `02_hybrid_product_search.py` Ã¢â‚¬â€ Combining dense semantic similarity with structured metadata/price filtering
- [ ] `03_product_qa_and_policy_agent.py` Ã¢â‚¬â€ Multi-source agent answering product specs and store return/shipping FAQs
- [ ] `04_order_and_comparison_agent.py` Ã¢â‚¬â€ Tool-calling LangGraph agent for order history lookups and side-by-side product comparisons
