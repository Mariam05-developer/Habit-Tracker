"""Streak and chart calculations.

A "period" is one day for a daily habit and one week (starting Monday) for a
weekly habit. We store each period as its first day, so the same functions work
for both kinds of habit.
"""

from datetime import timedelta


def period_start(day, frequency):
    if frequency == "weekly":
        return day - timedelta(days=day.weekday())  # that week's Monday
    return day


def period_length(frequency):
    if frequency == "weekly":
        return timedelta(days=7)
    return timedelta(days=1)


def current_streak(done, today, frequency):
    """Count completed periods in a row, going backwards from today."""
    period = period_start(today, frequency)
    # Today (or this week) isn't over yet, so not doing it doesn't break the streak.
    if period not in done:
        period -= period_length(frequency)

    streak = 0
    while period in done:
        streak += 1
        period -= period_length(frequency)
    return streak


def longest_streak(done, frequency):
    best = 0
    streak = 0
    previous = None
    for period in sorted(done):
        if previous is not None and period - previous == period_length(frequency):
            streak += 1
        else:
            streak = 1
        best = max(best, streak)
        previous = period
    return best


def periods_to_count(done, start, today, frequency):
    """Every period from start to now. The current one only counts once it's done."""
    periods = []
    period = period_start(start, frequency)
    while period <= period_start(today, frequency):
        periods.append(period)
        period += period_length(frequency)

    if periods and periods[-1] not in done:
        periods.pop()
    return periods


def percent(part, whole):
    if whole == 0:
        return 0
    return round(100 * part / whole)


def completion_rate(done, start, today, frequency):
    periods = periods_to_count(done, start, today, frequency)
    completed = [p for p in periods if p in done]
    return percent(len(completed), len(periods))


def monthly_rates(done, start, today, frequency):
    """Completion percentage for each of the last 6 months."""
    months = {}  # "Dec 2026" -> list of True/False, one per period
    for period in periods_to_count(done, start, today, frequency):
        label = period.strftime("%b %Y")
        months.setdefault(label, []).append(period in done)

    bars = []
    for label, results in months.items():
        bars.append({"label": label, "percent": percent(sum(results), len(results))})
    return bars[-6:]


def daily_overview(habits, today):
    """Percentage of daily habits completed on each of the last 30 days.

    habits is a list of (start_date, completed_days) pairs.
    """
    bars = []
    for days_ago in range(29, -1, -1):
        day = today - timedelta(days=days_ago)
        active = [done for start, done in habits if start <= day]
        if active:
            completed = sum(day in done for done in active)
            bars.append({
                "label": f"{day:%b} {day.day}",
                "percent": percent(completed, len(active)),
            })
    return bars


def heatmap(done, start, today, frequency):
    """One square per period for the last 26 weeks, oldest first."""
    this_monday = period_start(today, "weekly")
    period = this_monday - timedelta(weeks=25)

    squares = []
    while period <= today:
        if period in done:
            status = "done"
        elif period < period_start(start, frequency):
            status = "untracked"
        else:
            status = "missed"
        squares.append({"date": f"{period:%b} {period.day}", "status": status})
        period += period_length(frequency)
    return squares
