# CRUD-with-DB
# Task API

A small CRUD REST API for managing a to-do list, built with [FastAPI](https://fastapi.tiangolo.com/). Tasks are stored in a SQLite database file (`tasks.db`), so they survive server restarts. Three sample tasks are added the first time the server starts, when the table is empty.

Each task looks like this:

```json
{ "id": 1, "title": "Study Japanese", "done": true }
```

## Install & Run

Requires Python 3.10+. SQLite is built into Python, so nothing extra is needed for the database.

```bash
pip install "fastapi[standard]"
```

Start the server (one command):

```bash
fastapi dev main.py
```

The API is now available at http://127.0.0.1:8000, and interactive docs are at http://127.0.0.1:8000/docs.

> If the `fastapi` command isn't recognized (common on Windows), use `python -m fastapi dev main.py` instead.

## Endpoints

| Method | Path | Description | Success | Errors |
|--------|------|-------------|---------|--------|
| GET | `/` | API name, version and endpoint list | 200 | |
| GET | `/health` | Health check, returns `{"status": "ok"}` | 200 | |
| GET | `/tasks` | List all tasks | 200 | |
| GET | `/tasks/{task_id}` | Get one task by id | 200 | 404 if the id doesn't exist |
| POST | `/tasks` | Create a task. Body: `{"title": "Buy milk"}`. The id is assigned automatically by SQLite and `done` starts as `false` | 201 | 400 if the title is missing or empty |
| PUT | `/tasks/{task_id}` | Update a task. Body may include `title` (string) and/or `done` (boolean) | 200 | 400 if the body is empty or has the wrong types, 404 if the id doesn't exist |
| DELETE | `/tasks/{task_id}` | Delete a task | 204 (no body) | 404 if the id doesn't exist |

Error responses return JSON in this shape:

```json
{ "error": "Task 99 not found" }
```

## Example

Create a task:

```bash
curl -i -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d '{"title":"Buy milk"}'
```

Output:

```
HTTP/1.1 201 Created
date: Thu, 17 Dec 2026 02:07:13 GMT
server: uvicorn
content-length: 40
content-type: application/json

{"id":4,"title":"Buy milk","done":false}
```

> On Windows PowerShell, use `curl.exe` and escape the quotes: `curl.exe -i -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d "{\"title\":\"Buy milk\"}"`

## Swagger UI

Interactive docs are generated automatically at http://127.0.0.1:8000/docs while the server is running.

![Swagger UI showing all endpoints](swagger.JPG)

## Exploring the database

The data lives in `tasks.db`, which can be opened directly in [DB Browser for SQLite](https://sqlitebrowser.org/). Because the API and DB Browser read the same file, a change made by hand shows up in the API right away, with no server restart.

Query run by hand in the **Execute SQL** tab (followed by **Write Changes**):

```sql
UPDATE tasks SET done = 1;
```

It marked every task as completed, and `GET /tasks` immediately returned `"done": true` for all of them.
