from fastapi import FastAPI
app = FastAPI(title="Python to GenAI API", version="1.0.0")

@app.get("/")
def home() -> dict:
    return {"message": "Welcome to FastAPI!", "status": "running"}

@app.get("/items/{item_id}")
def get_item(item_id: int) -> dict:
    return {"item_id": item_id, "name": f"Item #{item_id}"}

@app.get("/search")
def search_items(keyword: str, limit: int = 10) -> dict:
    return {
        "keyword": keyword,
        "limit": limit,
        "results": [f"{keyword}_result_{i}" for i in range(1, limit + 1)],
    }

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)