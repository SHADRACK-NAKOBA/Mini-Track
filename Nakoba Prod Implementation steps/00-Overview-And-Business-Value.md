# 0. What MiniTrack Is, Why It Matters to a Business, and How I Built It

## What the app does

MiniTrack is a small task-tracking API for a team. It lets you:
- **Create** a task with a title, an optional description, and a priority
  (`low`, `medium`, `high`).
- **List** all tasks, or filter the list down to only completed or only open
  ones.
- **Look up** a single task by id.
- **Update** a task's title, description, or priority.
- **Mark a task complete**.
- **Delete** a task.

It's built on FastAPI (a Python web framework) with a plain SQLite database
— no external services, no paid infrastructure, no API keys. Every action is
available both as a JSON API (for other software to call) and through the
interactive `/docs` page (for a human to try by hand).

## Why this is useful to a business

Underneath the "practice repo" framing, MiniTrack is a working example of
the piece of software almost every team ends up needing: a shared, honest
record of *what work exists and what state it's in*.

- **Visibility.** Anyone with access to the API can see the full list of
  work, not just what's in someone's head or a private notebook. That's the
  difference between "I thought someone was handling that" and knowing for
  certain.
- **Accountability without process overhead.** There's no login flow, no
  workflow engine, no approval chain — just create, update, complete,
  delete. Small teams can adopt it in an afternoon instead of spending a
  quarter rolling out a heavyweight project-management tool.
- **Prioritization built in.** Every task carries a `priority`, and because
  it's now constrained to `low|medium|high` (see below), reports and
  dashboards built on top of this data can't be silently corrupted by a typo
  like `"asap!!"` or `"whenever"`.
- **Reliable filtering for reporting.** `GET /tasks?completed=true` gives a
  clean, trustworthy "what shipped" view; `?completed=false` gives a clean
  "what's still open" view — the kind of query a status update, a standup,
  or a lightweight dashboard would run every day.
- **A foundation, not a dead end.** Because it's a plain, well-tested REST
  API with no framework lock-in, it's a realistic starting point for a real
  internal tool — add authentication, a UI, or a Slack integration on top
  without having to rip anything out.
- **A safe place to practice the exact workflow used on real systems.** The
  course frames MiniTrack as a rehearsal for the Day 14 capstone precisely
  because the way you'd safely add a feature to this app — plan the change,
  implement it, review the diff, verify it with tests — is the same
  discipline you'd want on a production business system, just with lower
  stakes while you're building the habit.

## How I did the work

I used the **Plan → Implement → Review → Verify (PIRV)** loop this course
teaches, working from the four gaps the starter repo calls out in
`CLAUDE.md`:

1. **Planned against the stated gaps.** `CLAUDE.md` and the original
   `README.md` explicitly listed four intentional gaps (no delete endpoint,
   no input validation, no tests, an ignored `completed` filter). I treated
   that list as the spec.
2. **Implemented each gap as a small, isolated change:**
   - Added `DELETE /tasks/{id}` in `app/main.py` plus a `delete_task`
     function in `app/db.py`, keeping all SQLite access inside `db.py` per
     the project's own convention.
   - Tightened the `TaskIn` Pydantic model with a `Literal["low", "medium",
     "high"]` type for `priority` and a `field_validator` that strips and
     rejects a blank `title` — both surface as clean `422` responses instead
     of silently accepting bad data.
   - Threaded the `completed` query parameter from the route down into
     `db.get_all_tasks`, which now adds a `WHERE completed = ?` clause when
     a filter is requested.
   - Wrote an 11-test `pytest` suite (`tests/`) covering every route,
     including the failure paths (blank title, bad priority, missing id),
     using an isolated per-test SQLite file so tests never touch the real
     database.
3. **Reviewed** each diff before accepting it — checking that changes stayed
   inside the project's existing conventions (typed Pydantic models,
   `HTTPException(404)` for missing ids, no direct SQLite access from
   routes) rather than introducing new patterns.
4. **Verified** the work two ways before calling it done, matching the
   "Definition of done" in `CLAUDE.md`:
   - Ran `pytest -q` → **11 passed**.
   - Booted the app with `uvicorn app.main:app --reload` and confirmed all
     seven routes (including the new `DELETE`) appear and behave correctly
     at `http://127.0.0.1:8000/docs`.
5. **Documented the process** as a mentee-facing, click-by-click walkthrough
   (this folder) so the same result is reproducible by anyone, not just
   something that happened once in one session — with both an "ask Claude
   Code" path and a "write it by hand" path for every gap.
6. **Published** the finished repo to my own GitHub account, with commits
   authored under my name, so the work is version-controlled and shareable.

---
*Author: Shadrack Nakoba*
