from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from fastapi.responses import JSONResponse
import sqlite3

con = sqlite3.connect("tasks.db")
cur = con.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, title TEXT NOT NULL, done INTEGER DEFAULT 0)")

cur.execute("SELECT COUNT(*) FROM tasks") # Puts number of rows to cursor
count = cur.fetchone()[0] # Reads the value on the cursor

if count == 0:
    cur.execute("""INSERT INTO tasks(title, done) VALUES
        ("Study Japanese", 1),
        ("Cook Pancakes", 0),
        ("Take a Bath", 1)
    """)
    con.commit()

class Task(BaseModel):
    id: int  | None = None
    title: str | None = None
    done: bool | None = None

tasks_list = [
]

app = FastAPI()

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content=exc.detail)

@app.get("/", summary="Return the API name, version and available endpoints.")
async def root():
    return { "name": "Task API", "version": "1.0", "endpoints": ["/tasks"] }

@app.get("/health", summary="Check that the server is alive.")
async def root():
    return { "status": "ok" }

@app.get("/tasks", summary="List all tasks.")
async def all_tasks():
    cur.execute("SELECT * FROM tasks")
    rows = cur.fetchall()
    return [{"id": r[0], "title": r[1], "done": bool(r[2])} for r in rows]

@app.get("/tasks/{task_id}", summary="Get a single task by its id.")
async def find_task_id(task_id: int):
    cur.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    r = cur.fetchone()
    if r is None:
        raise HTTPException(status_code=404, detail={ "error": f"Task {task_id} not found" })
    return {"id": r[0], "title": r[1], "done": bool(r[2])}

@app.post("/tasks", status_code=201, summary="Create a new task from a title. The id is assigned automatically and done starts as false.")
async def create_item(new_task: Task):
    if new_task.title is None:
        raise HTTPException(status_code=400, detail={"error": "Missing Title"})
        
    elif new_task.title.strip() == "":
        raise HTTPException(status_code=400, detail={"error": "Empty Title"})
    
    cur.execute("INSERT INTO tasks (title, done) VALUES (?, ?)", (new_task.title, 0))
    new_id = cur.lastrowid
    con.commit()
    return {"id": new_id, "title": new_task.title, "done": False}

@app.put("/tasks/{task_id}", summary="Update the title and/or done status of a task.")
async def change_task(task_id: int, body: dict):
    cur.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    r = cur.fetchone()
    if r is None:
        raise HTTPException(status_code=404, detail={"error": "Unknown id"})

    elif "title" not in body.keys() and "done" not in body.keys():
        raise HTTPException(status_code=400, detail={"error": "Empty Body"})

    elif ("title" in body.keys() and not isinstance(body["title"], str)) or ("done" in body.keys() and not isinstance(body["done"], bool)):
            raise HTTPException(status_code=400, detail={"error": "Invalid Body"})

    cur.execute(
    "UPDATE tasks SET title = COALESCE(?, title), done = COALESCE(?, done) WHERE id = ?",
    (body.get("title"), body.get("done"), task_id),
    )

    con.commit()
    cur.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    r = cur.fetchone()
    return {"id": r[0], "title": r[1], "done": bool(r[2])}

@app.delete("/tasks/{task_id}", status_code=204, summary="Delete a task by its id.")
async def delete_task(task_id: int):
    cur.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    r = cur.fetchone()
    if r is None:
        raise HTTPException(status_code=404, detail={"error": "Unknown id"})

    cur.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    con.commit()
