# MiniTrack — Implementation Walkthrough (by Shadrack Nakoba)

This folder is a **click-by-click, code-included** guide to taking MiniTrack
from its starting "lab" state (four intentional gaps) to a fully working,
tested FastAPI app — and publishing your own copy to GitHub.

It documents exactly what was done to produce this repository, so you can
reproduce every step on your own machine and end up with the same result.

## Who this is for
Mentees on K21 Academy Course 2606 (Day 3 / Module 3 — "Designing Agents for
the SDLC") who want a self-contained reference alongside the live lab.

## How to use it
Work through the files **in order**. Each one is a self-contained stage:

| # | File | What you'll do |
|---|------|-----------------|
| 0 | [00-Overview-And-Business-Value.md](00-Overview-And-Business-Value.md) | What MiniTrack does, why it matters to a business, and how it was built |
| 1 | [01-Prerequisites.md](01-Prerequisites.md) | Install Python, Git, VS Code, create a GitHub account |
| 2 | [02-Get-The-Code.md](02-Get-The-Code.md) | Fork/clone the repo, open it in VS Code |
| 3 | [03-Explore-And-Run-Baseline.md](03-Explore-And-Run-Baseline.md) | Set up a virtual environment, run the app, see the 4 gaps live |
| 4 | [04-Implement-Gap1-Delete-Endpoint.md](04-Implement-Gap1-Delete-Endpoint.md) | Add `DELETE /tasks/{id}` |
| 5 | [05-Implement-Gap2-Validation.md](05-Implement-Gap2-Validation.md) | Reject blank titles and free-form priorities |
| 6 | [06-Implement-Gap3-Tests.md](06-Implement-Gap3-Tests.md) | Write the pytest suite |
| 7 | [07-Implement-Gap4-Completed-Filter.md](07-Implement-Gap4-Completed-Filter.md) | Make `?completed=` actually filter |
| 8 | [08-Verify-Everything-Works.md](08-Verify-Everything-Works.md) | Run `pytest -q`, check `/docs` |
| 9 | [09-Push-To-Your-Own-GitHub.md](09-Push-To-Your-Own-GitHub.md) | Create your own GitHub repo and push your work |

## Two ways to work through steps 4–7

Each of those files gives you **both**:
- **Option A — Use Claude Code (the PIRV loop)**: the exact prompt to paste
  into Claude Code, matching how this course teaches Plan → Implement →
  Review → Verify.
- **Option B — Write the code by hand**: the exact file, exact lines, and
  exact code to type yourself, if you want to practice without an AI
  assistant, or want to compare Claude's output against a known-good answer.

Both options converge on identical code, so you can mix and match.

## What "done" looks like
By the end of file 9 you will have:
- A working MiniTrack with all 4 lab gaps closed.
- An 11-test pytest suite, all green.
- Your own GitHub repository containing this project, pushed under your own
  account.

---
*Author: Shadrack Nakoba*
