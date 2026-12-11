"""Fill an empty database with sample habits. Run with: python seed.py"""

import random
from datetime import date, timedelta

import database

# name, frequency, chance of completing it on any day or week
SAMPLES = [
    ("Read 20 pages", "daily", 0.85),
    ("Drink 2L of water", "daily", 0.7),
    ("Stretch", "daily", 0.5),
    ("Long run", "weekly", 0.8),
]

database.init_db()

if database.get_habits():
    print("The database already has habits, so nothing was added.")
else:
    start = date.today() - timedelta(days=120)
    for name, frequency, chance in SAMPLES:
        database.add_habit(name, frequency, start)
        habit_id = max(habit["id"] for habit in database.get_habits())  # the new one

        step = 1 if frequency == "daily" else 7
        for offset in range(0, 121, step):
            if random.random() < chance:
                database.add_completion(habit_id, start + timedelta(days=offset))
    print("Added sample habits.")
