# 3. Set up your environment and run the baseline app

## 3.1 Create a virtual environment

In VS Code, open a terminal: menu **Terminal → New Terminal** (or `` Ctrl+` ``).

**Windows (PowerShell):**
```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```
If PowerShell blocks the activation script with an execution-policy error,
run this once, then retry activation:
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

**macOS/Linux:**
```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

You'll know it worked because your terminal prompt now starts with `(.venv)`.

## 3.2 Install dependencies

```powershell
pip install -r requirements.txt
```

This installs `fastapi`, `uvicorn`, `pydantic`, `httpx`, and `pytest` — all
pinned versions from `requirements.txt`.

## 3.3 Run the app

```powershell
uvicorn app.main:app --reload
```

You should see output ending in something like:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

## 3.4 Open the interactive docs

1. Open a browser and go to **http://127.0.0.1:8000/docs**.
2. You'll see the Swagger UI listing the existing endpoints: `/health`,
   `/tasks`, `/tasks/{task_id}`, `/tasks/{task_id}/complete`.
3. Notice there is **no `DELETE /tasks/{task_id}`** — that's gap #1.

## 3.5 See the other gaps live

With the server still running, open a **second** terminal (keep the first
one running the server) and try:

```powershell
# Gap #2: blank title is accepted (should be rejected)
curl -X POST http://127.0.0.1:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"\"}"

# Gap #2: any priority string is accepted (should be low|medium|high only)
curl -X POST http://127.0.0.1:8000/tasks -H "Content-Type: application/json" -d "{\"title\": \"demo\", \"priority\": \"asap!!\"}"

# Gap #4: ?completed= is accepted but has no effect on the result
curl "http://127.0.0.1:8000/tasks?completed=true"
```

All three currently "succeed" when they shouldn't (or ignore input they
should use) — these are exactly the four gaps you'll close.

## 3.6 Stop the server

Go back to the first terminal and press `Ctrl+C`.

Next: [04-Implement-Gap1-Delete-Endpoint.md](04-Implement-Gap1-Delete-Endpoint.md)
