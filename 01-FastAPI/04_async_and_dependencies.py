import asyncio
from typing import Annotated
from fastapi import Depends, FastAPI

app = FastAPI(title="Async & Dependencies API")


def pagination_params(skip: int = 0, limit: int = 10) -> dict:
    return {"skip": skip, "limit": limit}


PaginationDep = Annotated[dict, Depends(pagination_params)]


@app.get("/articles")
def list_articles(page: PaginationDep) -> dict:
    all_articles = [f"Article #{i}" for i in range(1, 51)]
    start = page["skip"]
    end = start + page["limit"]
    return {
        "skip": start,
        "limit": page["limit"],
        "items": all_articles[start:end],
    }


async def fetch_external_service(name: str, delay: float) -> str:
    await asyncio.sleep(delay)
    return f"{name} responded in {delay}s"


@app.get("/dashboard")
async def get_dashboard() -> dict:
    user_info, stats_info = await asyncio.gather(
        fetch_external_service("User Service", 0.5),
        fetch_external_service("Analytics Service", 0.5),
    )
    return {"user": user_info, "stats": stats_info}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)