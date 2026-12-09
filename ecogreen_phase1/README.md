# EcoGreen — Phase 1 foundation

A beginner-friendly Flask foundation for rebuilding EcoGreen with HTML, CSS, vanilla JavaScript, Python/Flask, and SQLite later in the project.

## Requirements

- Python 3.10 or newer
- VS Code (recommended)
- A terminal (PowerShell on Windows is fine)

## Run on Windows PowerShell

Open this folder in VS Code, then open **Terminal → New Terminal** and run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

If PowerShell blocks virtual-environment activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

Open this address in your browser:

```text
http://127.0.0.1:5000
```

Stop the development server with **Ctrl + C** in the terminal.

## Test the routes

With the virtual environment activated, run:

```powershell
python -m unittest discover -s tests -v
```

## What Phase 1 includes

- Flask application factory and local development server
- Home, Community, Ranks, Convert, Notifications, and Settings routes
- Shared dark EcoGreen layout
- Desktop sidebar and mobile bottom navigation (hybrid responsive layout)
- Initial design tokens and placeholder screens
- Route tests

## What is intentionally not built yet

- Real user accounts or authentication
- SQLite persistence
- Real EcoPoints calculations or transactions
- Final dashboard charts and activity flows
- Leaflet/OpenStreetMap reward map
- Actual partner or reward data

The values shown on the starter dashboard are demonstration values transcribed from the supplied reference screenshots. They are not live account data.

## Important security note

The built-in Flask development server and fallback secret key are for local development only. They must not be used as-is for a public production deployment.
