from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Task Manager CRUD API")


class TaskCreate(BaseModel):
    title: str
    done: bool = False


class Task(TaskCreate):
    id: int


tasks_db: dict[int, Task] = {
    1: Task(id=1, title="Learn Python Basics", done=True),
    2: Task(id=2, title="Build FastAPI CRUD", done=False),
}
next_id = 3


@app.get("/tasks", response_model=list[Task])
def get_all_tasks() -> list[Task]:
    return list(tasks_db.values())


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int) -> Task:
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks_db[task_id]


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task_in: TaskCreate) -> Task:
    global next_id
    new_task = Task(id=next_id, **task_in.model_dump())
    tasks_db[next_id] = new_task
    next_id += 1
    return new_task


@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task_in: TaskCreate) -> Task:
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task not found")
    updated = Task(id=task_id, **task_in.model_dump())
    tasks_db[task_id] = updated
    return updated


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int) -> dict:
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task not found")
    deleted_title = tasks_db.pop(task_id).title
    return {"message": f"Deleted task '{deleted_title}'"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)