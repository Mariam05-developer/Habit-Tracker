# Habit Tracker

A web app for tracking daily and weekly habits, made with Python, Flask and SQLite.

## Features

- Add daily or weekly habits
- Mark them done, including any of the last 7 days or weeks
- See current streak, longest streak and completion rate
- Charts: 26-week heatmap, monthly completion, and a 30-day overview

## How to run

```powershell
python -m venv .venv
```

```powershell
.venv\Scripts\python -m pip install -r requirements.txt
```

To add some sample habits (optional):

```powershell
.venv\Scripts\python seed.py
```

```powershell
.venv\Scripts\python app.py
```

Then open http://127.0.0.1:5000.

## Tests

```powershell
.venv\Scripts\python -m pytest
```

## Files

- `app.py`: Flask routes
- `database.py`: SQLite queries
- `stats.py`: streak and chart calculations
- `templates/`, `static/`: the pages and styling

## How streaks work

A daily habit repeats every day and a weekly habit every Monday-to-Sunday week. Each
completion is converted to the start of its day or week, so one streak function handles
both. A streak doesn't break until a full day or week has been missed.

## Possible improvements

- User accounts
- Editing a habit's name
- Time zone support (it currently uses the computer's date)
