"""Pure streak calculations over sets of logged dates."""

from datetime import date, timedelta


def current_streak(dates: set[date], today: date) -> int:
    """Consecutive logged days counting back from today.

    A streak ending yesterday still counts (it is not broken until the
    day ends); today's own status is reported separately as today_done.
    """
    start = today if today in dates else today - timedelta(days=1)
    if start not in dates:
        return 0
    count = 0
    day = start
    while day in dates:
        count += 1
        day -= timedelta(days=1)
    return count


def longest_streak(dates: set[date]) -> int:
    best = 0
    run = 0
    prev = None
    for day in sorted(dates):
        run = run + 1 if prev == day - timedelta(days=1) else 1
        best = max(best, run)
        prev = day
    return best
