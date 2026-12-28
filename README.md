# Expense Tracker

A practice project built with Python to record and manage daily expenses.

## Features
- Add, view, edit and delete expenses
- Search by category or note
- Category-wise summary
- Login page
- SQLite database

## Technologies
Python, Flask, SQLite, Tkinter, Matplotlib

## How to run the web app
```
python -m pip install flask
python web_app.py
```
Then open http://127.0.0.1:5000

Login: `admin` / `change-me-123` (demo password)

## Other versions
- `expense_tracker.py`: menu-based app (CSV)
- `app.py`: window app (CSV)
- `app_sqlite.py`: window app (SQLite)
- `chart.py`: category chart from CSV data

The window apps and chart also need: `python -m pip install matplotlib`
