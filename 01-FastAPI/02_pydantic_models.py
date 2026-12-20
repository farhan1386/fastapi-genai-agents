from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Pydantic Validation API")


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    email: str
    age: int = Field(ge=18, le=100)
    password: str = Field(min_length=6)
    skills: list[str] = Field(default_factory=list)


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    age: int
    skills: list[str]


@app.post("/users", response_model=UserResponse, status_code=201)
def create_user(user: UserCreate) -> dict:
    return {"id": 101, **user.model_dump()}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)