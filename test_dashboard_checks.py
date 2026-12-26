"""Synthetic dashboard checks. Run with python -m unittest -v."""

import unittest

from binomo_refresh import Journal
from quotex_window import closed_window


def page(*pairs):
    return {"data": {"standard_trade_deals": [
        {"uuid": key, "status": status} for key, status in pairs
    ]}}


def bar(t, close=101):
    return dict(time=t, open=100, high=105, low=99, close=close)


class JournalChecks(unittest.TestCase):
    def setUp(self):
        self.j = Journal()
        self.j.apply(1, page(("demo-1", "pending")))

    def test_late_and_replayed_responses(self):
        self.assertEqual(self.j.apply(3, page(("demo-1", "won"))), "updated")
        for n in (2, 3):
            self.assertEqual(self.j.apply(n, page(("demo-1", "pending"))), "ignored")
        self.assertEqual(self.j.trades, {"demo-1": "won"})

    def test_failure_keeps_last_success(self):
        self.assertEqual(self.j.apply(3, None), "failed")
        self.assertEqual(self.j.apply(2, page()), "ignored")
        self.assertEqual(self.j.last_success, 1)
        self.assertEqual(self.j.trades, {"demo-1": "pending"})

    def test_empty_is_success(self):
        self.assertEqual(self.j.apply(2, page()), "empty")
        self.assertEqual(self.j.last_success, 2)
        self.assertEqual(len(self.j.trades), 1)

    def test_invalid_page_has_no_partial_update(self):
        for n, payload in enumerate([{}, page(("demo-1", "won"), ("", "tie"))], 2):
            self.assertEqual(self.j.apply(n, payload), "invalid")
            self.assertEqual(self.j.trades, {"demo-1": "pending"})
            self.assertEqual(self.j.last_success, 1)

    def test_conflict_then_recovery(self):
        self.assertEqual(self.j.apply(2, page(("x", "won"), ("x", "lost"))), "conflict")
        self.assertNotIn("x", self.j.trades)
        self.assertEqual(self.j.apply(3, page(("x", "tie"), ("x", "tie"))), "updated")
        self.assertEqual(self.j.trades, {"demo-1": "pending", "x": "tie"})

    def test_bad_request_id(self):
        for n in (0, True, 2.5):
            with self.assertRaises(ValueError):
                self.j.apply(n, page())


class WindowChecks(unittest.TestCase):
    def test_both_edges_and_overlap(self):
        rows, gaps = closed_window([bar(180), bar(60), bar(120), bar(120, 103),
                                    bar(300)], as_of=330)
        self.assertEqual([row[0] for row in rows], [60, 120, 180])
        self.assertEqual(rows[1][-1], 103)
        self.assertEqual(gaps, [0, 240])

    def test_last_second_and_boundary(self):
        self.assertEqual(closed_window([bar(60)], as_of=119, minutes=1), ([], [0]))
        self.assertEqual(closed_window([bar(60)], as_of=120, minutes=1)[1], [])

    def test_empty_and_failed_differ(self):
        self.assertEqual(closed_window([], as_of=120, minutes=2), ([], [0, 60]))
        with self.assertRaises(ValueError):
            closed_window(None, as_of=120)

    def test_internal_gap_and_old_row(self):
        rows, gaps = closed_window([bar(0), bar(60), bar(180)], as_of=240, minutes=3)
        self.assertEqual([row[0] for row in rows], [60, 180])
        self.assertEqual(gaps, [120])

    def test_invalid_input(self):
        for data in ([bar(1)], [bar(0, 106)], [bar(60, float("nan"))]):
            with self.assertRaises(ValueError):
                closed_window(data, as_of=300)
        for seconds, size in [(True, 5), (60, 0), (60, 2.5)]:
            with self.assertRaises(ValueError):
                closed_window([], as_of=seconds, minutes=size)
