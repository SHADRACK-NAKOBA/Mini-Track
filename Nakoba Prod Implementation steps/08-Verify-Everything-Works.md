# 8. Verify everything works (Definition of Done)

This matches the "Definition of done" in `CLAUDE.md` — every change needs a
way to be verified before you consider it complete.

## 8.1 Run the full test suite

```powershell
pytest -q
```
Expected output:
```
...........                                                              [100%]
11 passed in 0.9s
```
(You may see a `DeprecationWarning` about `on_event` — that's pre-existing
and unrelated to your changes; it's safe to ignore.)

If anything fails, read the pytest output — it tells you the exact
assertion and file/line that failed. Fix the corresponding step (4–7) and
re-run.

## 8.2 Boot the app and check `/docs`

```powershell
uvicorn app.main:app --reload
```
1. Open **http://127.0.0.1:8000/docs** in your browser.
2. Confirm you can see **all seven** routes:
   - `GET /health`
   - `GET /tasks`
   - `GET /tasks/{task_id}`
   - `POST /tasks`
   - `PATCH /tasks/{task_id}`
   - `POST /tasks/{task_id}/complete`
   - `DELETE /tasks/{task_id}` ← new in this walkthrough
3. Click on `POST /tasks`, then **Try it out**, then submit a request with
   `"title": ""` — confirm you get a `422 Unprocessable Entity` response,
   not a `201`.
4. Click on `DELETE /tasks/{task_id}`, **Try it out**, enter an id that
   doesn't exist (e.g. `9999`) — confirm you get `404`.
5. Stop the server with `Ctrl+C`.

## 8.3 (Optional) seed some demo data to poke around manually

```powershell
python seed_data.py
uvicorn app.main:app --reload
```
Then browse `/docs` and try `GET /tasks?completed=false` to see the filter
in action against real seeded rows.

Once `pytest -q` is green and `/docs` shows all seven routes behaving
correctly, you're done with the implementation. Next you'll publish this to
your own GitHub account.

Next: [09-Push-To-Your-Own-GitHub.md](09-Push-To-Your-Own-GitHub.md)
