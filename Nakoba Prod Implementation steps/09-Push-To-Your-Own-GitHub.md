# 9. Push your work to your own GitHub

At this point your local clone has all four gaps closed and a passing test
suite. Since you cloned **your own fork** in step 2, `origin` already points
at your GitHub account — you just need to commit and push.

## 9.1 Make sure commits are attributed to you

So the GitHub repo shows you as the author of every commit (and therefore
its contributor), set your identity for this repository:

```powershell
git config user.name "Your Full Name"
git config user.email "your.email@example.com"
```

Use the same email as your GitHub account if you want commits linked to
your GitHub profile picture/history.

> This sets the identity **for this repo only** (no `--global` flag), so it
> won't affect your other projects.

## 9.2 Check what changed

```powershell
git status
git diff
```
Confirm you're only seeing the files you intentionally touched: `app/main.py`,
`app/db.py`, `tests/`, and any docs you updated.

## 9.3 Stage and commit

```powershell
git add app/main.py app/db.py tests/ README.md CLAUDE.md
git commit -m "Close all four MiniTrack lab gaps: delete endpoint, validation, tests, completed filter"
```

## 9.4 Push

```powershell
git push origin main
```

If this is the very first push and Git asks you to authenticate:
- A browser window opens asking you to **Authorize Git Credential Manager**
  — click **Authorize**, sign in to GitHub if prompted, then return to the
  terminal.

## 9.5 Confirm on GitHub

1. Go to `https://github.com/<your-username>/Mini-Track` (or whatever you
   named your fork).
2. Click the **`<> Code`** tab if you're not already there — confirm your
   latest commit message appears at the top of the file list.
3. Click the **Insights** tab, then **Contributors** in the left sidebar —
   confirm you're listed. (GitHub computes "Contributors" automatically from
   commit authorship — there's nothing to toggle manually. If you forked
   from another author's repo, their earlier commits will still show them as
   a contributor on that history; only your own new commits will attribute
   to you. If you want a repo with **only your commits**, create a brand
   new empty repository instead of forking — see 9.6.)

## 9.6 (Alternative) Start a brand-new repo instead of a fork

If you'd rather have a clean repository with no prior commit history from
the course starter repo:

1. Go to https://github.com/new
2. **Repository name**: `Mini-Track`
3. Choose **Public** or **Private**.
4. Leave "Initialize this repository with a README" **unchecked** (you
   already have files locally).
5. Click **Create repository**.
6. Back in your terminal, inside your local project folder:
   ```powershell
   git remote remove origin
   git remote add origin https://github.com/<your-username>/Mini-Track.git
   git branch -M main
   git add -A
   git commit -m "Initial commit: MiniTrack with all lab gaps closed"
   git push -u origin main
   ```
7. Refresh the GitHub page — your files and a single commit authored by you
   now appear, and you're the sole contributor by construction.

## 9.7 Add your license/README polish (optional)

Feel free to personalize `README.md` with your name and a link back to this
walkthrough folder before your final push — that's exactly what this
reference implementation does.

---
You're done. You now have a working MiniTrack with all four lab gaps closed,
a green test suite, and your own GitHub repository to show for it.
