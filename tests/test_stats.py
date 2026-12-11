from datetime import date

import stats

TODAY = date(2026, 3, 11)  # a Wednesday


def test_period_start_for_weekly_is_monday():
    assert stats.period_start(TODAY, "weekly") == date(2026, 3, 9)


def test_current_streak_survives_until_today_is_over():
    done = {date(2026, 3, 9), date(2026, 3, 10)}
    assert stats.current_streak(done, TODAY, "daily") == 2


def test_current_streak_breaks_after_a_missed_day():
    done = {date(2026, 3, 8), date(2026, 3, 9)}
    assert stats.current_streak(done, TODAY, "daily") == 0


def test_weekly_streak():
    done = {date(2026, 2, 23), date(2026, 3, 2)}
    assert stats.current_streak(done, TODAY, "weekly") == 2


def test_longest_streak():
    done = {date(2026, 3, 1), date(2026, 3, 2), date(2026, 3, 3), date(2026, 3, 7)}
    assert stats.longest_streak(done, "daily") == 3
    assert stats.longest_streak(set(), "daily") == 0


def test_completion_rate_skips_an_unfinished_today():
    done = {date(2026, 3, 9)}
    assert stats.completion_rate(done, date(2026, 3, 9), TODAY, "daily") == 50


def test_monthly_rates():
    done = {date(2026, 2, 28), date(2026, 3, 1)}
    bars = stats.monthly_rates(done, date(2026, 2, 28), date(2026, 3, 2), "daily")
    assert bars == [{"label": "Feb 2026", "percent": 100}, {"label": "Mar 2026", "percent": 100}]
