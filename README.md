# Bluestock Mutual Fund Analytics Platform

End-to-end educational capstone based on the 10 supplied CSV datasets and the Bluestock capstone brief.

## Stack
Python, Pandas, NumPy, SQLite, SQL, Matplotlib, Seaborn, Streamlit, Plotly.

## Project structure
- `data/raw/` — original supplied CSV datasets (keep unchanged)
- `src/` — Python ETL and analytics modules
- `sql/` — database schema and analytical queries
- `notebooks/` — exploratory analysis notebooks
- `outputs/` — generated database and cleaned exports
- `reports/` — final report and presentation materials
- `app.py` — interactive dashboard (added in a later stage)

## Setup (Windows PowerShell)
```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this once in the current terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Current stage
Stage 1: project workspace and Python environment. Do not edit files inside `data/raw/`.
