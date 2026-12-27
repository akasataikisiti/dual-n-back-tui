"""Calendar and performance summaries for locally completed rounds."""

from collections import Counter
from datetime import date, timedelta

DAY = timedelta(days=1)
WEEKS = 22


def date_records(records, anchor):
    """v1.0 stored only month/day, newest first. Anchor to file's local date."""
    for record in records:
        if "day" not in record:
            month, day = map(int, record["date"].split()[0].split("/"))
            year = anchor.year - ((month, day) > (anchor.month, anchor.day))
            for candidate in range(year, year - 9, -1):
                try:
                    record["day"] = date(candidate, month, day).isoformat()
                    break
                except ValueError:
                    continue
        if "day" in record:
            anchor = date.fromisoformat(record["day"])
    return records


def activity(records):
    return Counter(date.fromisoformat(r["day"]) for r in records if "day" in r)


def streaks(days, today):
    """A streak is still live if the last round was yesterday."""
    best = run = 0
    previous = None
    for day in sorted(d for d in days if d <= today):
        run = run + 1 if previous == day - DAY else 1
        best = max(best, run)
        previous = day
    return (run if previous in (today, today - DAY) else 0), best


def calendar_start(day):
    return day - timedelta(days=day.weekday(), weeks=WEEKS - 1)


def percent(n, total):
    return f"{100 * n / total:.0f}%" if total else "—"


def metrics(counts):
    hits, misses, false, reject = (
        counts.get(k, 0) for k in ("hit", "miss", "false", "reject")
    )
    timed = counts.get("timed", 0)
    return (
        percent(hits, hits + misses),
        percent(false, false + reject),
        percent(hits + reject, hits + misses + false + reject),
        str(round(counts["ms"] / timed)) if timed else "—",
    )


def summarize(records):
    totals = [Counter() for _ in range(4)]
    for record in records:
        for i in record["mode"][3]:
            totals[i].update(record["stats"][i])
    return totals


def record_answers(totals, feedback, responses):
    for i, status in feedback.items():
        totals[i][status] += 1
        if status == "hit":
            totals[i]["ms"] += responses[i]
            totals[i]["timed"] += 1
