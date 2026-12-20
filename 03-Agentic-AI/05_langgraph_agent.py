"""Stateful ReAct Agent with tool calling and memory using LangGraph."""

import os
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langchain.agents import create_agent

load_dotenv()

BASE_URL = os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1")
API_KEY = os.getenv("OPENAI_API_KEY", "ollama")
CHAT_MODEL = os.getenv("CHAT_MODEL", "llama3.2")

@tool
def get_leave_balance(employee_id: str) -> str:
    """Fetch remaining paid and sick leave days for an employee."""
    balances = {
        "EMP101": "18 paid leaves and 8 sick leaves remaining.",
        "EMP102": "12 paid leaves and 10 sick leaves remaining.",
    }
    return balances.get(employee_id.upper(), "Employee ID not found.")

@tool
def calculate_reimbursement(item_cost: float, annual_cap: float = 15000.0) -> str:
    """Calculate approved home-office reimbursement up to the Rs 15,000 cap."""
    approved = min(item_cost, annual_cap)
    return f"Approved: Rs {approved:,.2f} (Rejected excess: Rs {max(0.0, item_cost - annual_cap):,.2f})"

llm = ChatOpenAI(base_url=BASE_URL, api_key=API_KEY, model=CHAT_MODEL, temperature=0.0)
memory = MemorySaver()

agent = create_agent(
    model=llm,
    tools=[get_leave_balance, calculate_reimbursement],
    checkpointer=memory,
)

if __name__ == "__main__":
    config = {"configurable": {"thread_id": "session-farhan-01"}}
    turn_1 = agent.invoke(
        {"messages": [("user", "Check leave balance for EMP101 and calculate reimbursement for a Rs 18,500 monitor.")]},
        config=config,
    )
    print("Turn 1:", turn_1["messages"][-1].content)

    turn_2 = agent.invoke(
        {"messages": [("user", "How many sick leaves did that employee have?")]},
        config=config,
    )
    print("Turn 2:", turn_2["messages"][-1].content)