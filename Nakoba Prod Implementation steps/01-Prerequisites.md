# 1. Prerequisites

Install these before touching the code. Click-by-click for Windows; Mac/Linux
notes included where it differs.

## 1.1 Python 3.11, 3.12, or 3.13

MiniTrack's pinned `pydantic` version does not have prebuilt wheels for
Python 3.14+, so you need 3.11–3.13.

**Windows:**
1. Go to https://www.python.org/downloads/windows/
2. Click the installer for **Python 3.12.x** (e.g. "Windows installer (64-bit)").
3. Run the downloaded `.exe`.
4. On the first install screen, **check the box "Add python.exe to PATH"** at
   the bottom before clicking anything else.
5. Click **Install Now**.
6. When it finishes, click **Close**.
7. Verify: open **PowerShell** and run:
   ```powershell
   py --list
   ```
   You should see `3.12` in the list.

**macOS:**
1. Install via [Homebrew](https://brew.sh): `brew install python@3.12`
2. Verify: `python3.12 --version`

## 1.2 Git

**Windows:**
1. Go to https://git-scm.com/download/win
2. The download starts automatically. Run the installer.
3. Click **Next** through the setup screens — the defaults are fine for this
   project.
4. On the "Adjusting your PATH environment" screen, keep the default
   **"Git from the command line and also from 3rd-party software"** selected.
5. Click **Install**, then **Finish**.
6. Verify: open PowerShell and run `git --version`.

**macOS:** `brew install git` (or use Xcode Command Line Tools).

## 1.3 A code editor — VS Code

1. Go to https://code.visualstudio.com/
2. Click the big **Download for Windows** (or macOS) button.
3. Run the installer, accept the license, click **Next** through the
   defaults, then **Install**.
4. On the "Select Additional Tasks" screen, check **"Add to PATH"**.
5. Click **Finish** — VS Code opens automatically.

## 1.4 A GitHub account

1. Go to https://github.com/signup
2. Enter your email, click **Continue**.
3. Create a password, click **Continue**.
4. Choose a username, click **Continue**.
5. Complete the verification puzzle.
6. Confirm your email via the code GitHub sends you.

You now have everything needed for the rest of this walkthrough.

## 1.5 (Optional but recommended) Claude Code

If you want to follow the "Option A — Use Claude Code" path in later steps:
1. Go to https://claude.com/product/claude-code
2. Follow the install instructions for your OS (it installs via `npm` or a
   native installer, depending on platform).
3. Verify: run `claude --version` in a terminal.
4. Sign in with your Claude account when prompted on first run.

Next: [02-Get-The-Code.md](02-Get-The-Code.md)
