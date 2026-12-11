"""Habit tracker web app. Run with: python app.py"""

import secrets
from datetime import date, timedelta

from flask import Flask, abort, redirect, render_template, request, session, url_for

import database
import stats

app = Flask(__name__)
app.secret_key = secrets.token_hex()
database.init_db()


@app.before_request
def check_form_token():
    """Block forms submitted from other websites (CSRF protection)."""
    if "token" not in session:
        session["token"] = secrets.token_hex()
    if request.method == "POST" and request.form.get("token") != session["token"]:
        abort(400)


def load_habit(habit):
    """Combine a habit's database row with its streaks and recent history."""
    today = date.today()
    frequency = habit["frequency"]
    days = database.get_completions(habit["id"])
    done = {stats.period_start(day, frequency) for day in days}
    # Past days can be filled in, so history may start before the habit was made.
    start = min(days + [date.fromisoformat(habit["created_on"])])

    # The 7 most recent days or weeks, shown as buttons.
    recent = []
    for i in range(6, -1, -1):
        period = stats.period_start(today, frequency) - i * stats.period_length(frequency)
        recent.append({
            "date": period.isoformat(),
            "top": period.strftime("%a" if frequency == "daily" else "%b"),
            "bottom": period.day,
            "done": period in done,
        })

    return {
        "id": habit["id"],
        "name": habit["name"],
        "frequency": frequency,
        "unit": "day" if frequency == "daily" else "week",
        "start": start,
        "done": done,
        "recent": recent,
        "current": stats.current_streak(done, today, frequency),
        "longest": stats.longest_streak(done, frequency),
        "rate": stats.completion_rate(done, start, today, frequency),
    }


@app.route("/")
def index():
    habits = [load_habit(row) for row in database.get_habits()]
    daily = [(h["start"], h["done"]) for h in habits if h["frequency"] == "daily"]
    return render_template(
        "index.html",
        habits=habits,
        today=date.today(),
        overview=stats.daily_overview(daily, date.today()),
    )


@app.route("/habits", methods=["POST"])
def add_habit():
    name = request.form.get("name", "").strip()
    frequency = request.form.get("frequency")
    if name and len(name) <= 80 and frequency in ("daily", "weekly"):
        database.add_habit(name, frequency, date.today())
    return redirect(url_for("index"))


@app.route("/habits/<int:habit_id>")
def habit_page(habit_id):
    row = database.get_habit(habit_id)
    if row is None:
        abort(404)
    habit = load_habit(row)
    args = (habit["done"], habit["start"], date.today(), habit["frequency"])
    return render_template(
        "habit.html",
        habit=habit,
        months=stats.monthly_rates(*args),
        squares=stats.heatmap(*args),
    )


@app.route("/habits/<int:habit_id>/toggle", methods=["POST"])
def toggle(habit_id):
    """Mark a day or week as done, or undo it."""
    habit = database.get_habit(habit_id)
    if habit is None:
        abort(404)
    try:
        day = date.fromisoformat(request.form.get("date", ""))
    except ValueError:
        abort(400)
    if day > date.today():
        abort(400)

    # For a weekly habit, any completion in the same week counts.
    start = stats.period_start(day, habit["frequency"])
    end = start + stats.period_length(habit["frequency"])
    matches = [d for d in database.get_completions(habit_id) if start <= d < end]

    if matches:
        for match in matches:
            database.remove_completion(habit_id, match)
    else:
        database.add_completion(habit_id, day)

    if request.form.get("page") == "habit":
        return redirect(url_for("habit_page", habit_id=habit_id))
    return redirect(url_for("index"))


@app.route("/habits/<int:habit_id>/delete", methods=["POST"])
def delete(habit_id):
    database.delete_habit(habit_id)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run()
