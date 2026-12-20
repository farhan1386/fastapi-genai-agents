"""LangChain RAG pipeline and tool-calling agent using OpenAI-compatible Ollama."""

import os
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

load_dotenv()

BASE_URL = os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1")
API_KEY = os.getenv("OPENAI_API_KEY", "ollama")
CHAT_MODEL = os.getenv("CHAT_MODEL", "llama3.2")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")

# 1. LangChain LLM & Embeddings
llm = ChatOpenAI(base_url=BASE_URL, api_key=API_KEY, model=CHAT_MODEL, temperature=0.1)
embeddings = OpenAIEmbeddings(base_url=BASE_URL, api_key=API_KEY, model=EMBED_MODEL)

# 2. Vector Store + Retriever
docs = [
    Document(page_content="Engineers receive 24 annual paid leaves and 10 sick leaves."),
    Document(page_content="Hybrid work policy allows remote work every Wednesday and Friday."),
    Document(page_content="Home-office equipment reimbursement is capped at Rs 15,000 annually."),
]
vectorstore = Chroma.from_documents(documents=docs, embedding=embeddings)
retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

# 3. LCEL RAG Chain
prompt = ChatPromptTemplate.from_template(
    "Answer strictly from Context:\n{context}\n\nQuestion: {question}"
)
rag_chain = (
    {"context": retriever | (lambda d: "\n".join(x.page_content for x in d)), "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

# 4. LangChain Tool-Calling Example
@tool
def calculate_reimbursement(item_cost: float, cap: float = 15000.0) -> str:
    """Calculate approved reimbursement amount up to the Rs 15,000 annual cap."""
    approved = min(item_cost, cap)
    return f"Approved reimbursement: Rs {approved:,.2f} (Cap: Rs {cap:,.2f})"

llm_with_tools = llm.bind_tools([calculate_reimbursement])

if __name__ == "__main__":
    print("LangChain RAG:", rag_chain.invoke("How many sick leaves and WFH days do we get?"))
    ai_msg = llm_with_tools.invoke("I bought a monitor for Rs 18500. How much is approved?")
    print("Tool Calls:", ai_msg.tool_calls)
