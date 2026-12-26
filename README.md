# PARSA Lua Executor

A desktop editor for running standard Lua scripts locally.

## Features
- Dark purple CustomTkinter interface
- Lua editor, console output and error display
- Open and save .lua files
- Windows EXE build through GitHub Actions

## Important
This is a standalone Lua sandbox. It does not attach to, inject into, or modify Roblox. Roblox APIs such as `game`, `workspace`, and `Instance` are not available.

## Build
GitHub Actions runs automatically on pushes to `main`, or manually:
1. Open the repository's Actions tab.
2. Select **Build PARSA Lua Executor for Windows**.
3. Choose **Run workflow**.
4. When complete, open the run summary and download **PARSA-Lua-Executor-Windows** under Artifacts.

To run from source on Windows 10:
```bat
py -3.11 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```
