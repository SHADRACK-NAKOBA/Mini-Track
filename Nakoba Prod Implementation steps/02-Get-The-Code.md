# 2. Get the code

You'll fork the course starter repo to your own GitHub account, then clone
your fork to your computer.

## 2.1 Fork the starter repo (click-by-click)

1. In your browser, go to the course starter repo:
   `https://github.com/deepakbabel23/minitrack`
2. Click the **Fork** button in the top-right corner of the page.
3. On the "Create a new fork" screen:
   - **Owner**: your own GitHub account (already selected).
   - **Repository name**: leave as `minitrack`, or rename it — the walkthrough
     later has you push to a repo named `Mini-Track` under your account, so
     feel free to type `Mini-Track` here directly.
   - Leave **"Copy the main branch only"** checked.
4. Click **Create fork**.
5. GitHub redirects you to your own copy, e.g.
   `https://github.com/<your-username>/Mini-Track`.

## 2.2 Clone it to your machine

1. On your fork's GitHub page, click the green **Code** button.
2. Make sure the **HTTPS** tab is selected.
3. Click the copy icon next to the URL to copy it.
4. Open **PowerShell** (Windows) or **Terminal** (Mac/Linux).
5. Navigate to where you want the project, e.g.:
   ```powershell
   cd ~/Desktop
   ```
6. Clone it (paste the URL you copied):
   ```powershell
   git clone https://github.com/<your-username>/Mini-Track.git
   cd Mini-Track
   ```

## 2.3 Open it in VS Code

1. In the same terminal, inside the `Mini-Track` folder, run:
   ```powershell
   code .
   ```
   (If `code .` doesn't do anything, open VS Code manually, then
   **File → Open Folder…** and select the `Mini-Track` folder.)
2. In VS Code's left sidebar (Explorer), confirm you see:
   ```
   Mini-Track/
   ├─ app/
   │  ├─ main.py
   │  └─ db.py
   ├─ CLAUDE.md
   ├─ requirements.txt
   ├─ seed_data.py
   └─ README.md
   ```

Next: [03-Explore-And-Run-Baseline.md](03-Explore-And-Run-Baseline.md)
