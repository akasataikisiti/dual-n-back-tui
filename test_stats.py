import unittest
from collections import Counter
from datetime import date

from dual_n_back_tui.stats import (
    DAY,
    WEEKS,
    activity,
    calendar_start,
    date_records,
    metrics,
    record_answers,
    streaks,
    summarize,
)


class StatsTests(unittest.TestCase):
    def test_year_rollover(self):
        records = [
            {"date": stamp} for stamp in ("01/02 00:01", "12/31 21:47", "02/29 12:05")
        ]
        date_records(records, date(2025, 1, 3))
        self.assertEqual(
            [r["day"] for r in records], ["2025-01-02", "2024-12-31", "2024-02-29"]
        )
        date_records(records, date(2027, 12, 25))
        self.assertEqual(records[0]["day"], "2025-01-02")

    def test_calendar(self):
        today = date(2026, 12, 27)
        days = activity(
            [{"day": (today - i * DAY).isoformat()} for i in [1, 1, 2, 4, 5, 6]]
        )
        self.assertEqual(days[today - DAY], 2)
        self.assertEqual(streaks(days, today), (2, 3))
        self.assertEqual(streaks(days, today + DAY), (0, 3))
        self.assertEqual(streaks({}, today), (0, 0))
        self.assertEqual(calendar_start(today).weekday(), 0)
        self.assertEqual((today - calendar_start(today)).days, WEEKS * 7 - 1)

    def test_accuracy_and_time(self):
        totals = [Counter() for _ in range(4)]
        record_answers(totals, {0: "hit", 3: "false"}, {0: 400, 3: 80})
        record_answers(totals, {0: "hit", 3: "reject"}, {0: 700})
        mode = [2, 3, 2, [0, 3]]
        merged = summarize(
            [
                dict(mode=mode, stats=totals),
                dict(mode=mode, stats=[dict(hit=1, miss=1), {}, {}, dict(reject=2)]),
            ]
        )
        self.assertEqual(metrics(merged[0]), ("75%", "—", "75%", "550"))
        self.assertEqual(metrics(merged[3]), ("—", "25%", "75%", "—"))
        self.assertEqual(metrics(merged[1]), ("—",) * 4)
        self.assertEqual(metrics(sum(merged, Counter())), ("75%", "25%", "75%", "550"))
