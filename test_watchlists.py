"""Synthetic tests for three independent dashboard examples."""

import unittest

from iq_watchlist import group_watchlist
from olymp_payout_board import payout_rows
from pocket_watchlist import watch


class PocketWatchTests(unittest.TestCase):
    def test_open_at_start_is_not_a_reopening(self):
        self.assertEqual(list(watch([True, True])), ["open", "open"])

    def test_one_notification_per_sequence(self):
        flags = [False, True, True, True, False, True, True]
        self.assertEqual([i for i, state in enumerate(watch(flags), 1)
                          if state == "open / reopened"], [3, 7])

    def test_unknown_breaks_confirmation(self):
        self.assertEqual(list(watch([False, True, None, True, True]))[-3:],
                         ["unknown", "open", "open"])

    def test_closed_cancels_candidate(self):
        self.assertEqual(list(watch([False, True, False, True]))[-1],
                         "open / waiting for confirmation")

    def test_invalid_flag(self):
        for value in (0, 1, "False"):
            with self.assertRaises(ValueError):
                list(watch([value]))


class IQWatchTests(unittest.TestCase):
    def test_separate_markets(self):
        snapshot = {"binary": {"A": {"open": True}},
                    "digital": {"A": {"open": False}}}
        result = group_watchlist(snapshot, ["A"])
        self.assertEqual(result["binary"]["open"], ["A"])
        self.assertEqual(result["digital"]["closed"], ["A"])
        self.assertEqual(result["turbo"]["unknown"], ["A"])

    def test_unknown_values(self):
        for row in (None, {}, {"open": 1}, {"open": "False"}):
            result = group_watchlist({"binary": {"A": row}}, ["A"])
            self.assertEqual(result["binary"]["unknown"], ["A"])

    def test_missing_snapshot(self):
        for snapshot in (None, {}, []):
            with self.assertRaises(ValueError):
                group_watchlist(snapshot, ["A"])

    def test_unique_symbols_keep_first_order(self):
        groups = group_watchlist({"digital": {}}, ["B", "A", "A", "B_OTC"])
        self.assertEqual(groups["digital"]["unknown"], ["B", "A", "B_OTC"])

    def test_blank_symbol(self):
        with self.assertRaises(ValueError):
            group_watchlist({"turbo": {}}, [" "])


class OlympPayoutTests(unittest.TestCase):
    def rows(self, rates, now=130):
        return payout_rows(["A", "A_OTC"], rates, received_at=100, now=now, max_age=30)

    def test_zero_and_absent(self):
        self.assertEqual(self.rows({"A": 0}), [("A", "0%", 30), ("A_OTC", "unavailable", 30)])

    def test_age_limit(self):
        self.assertEqual(self.rows({"A": 82})[0][1], "82%")
        self.assertEqual(self.rows({"A": 82}, 131)[0], ("A", "stale (last 82%)", 31))

    def test_different_symbols(self):
        rows = self.rows({"A": 80, "A_OTC": 77.5})
        self.assertEqual([row[1] for row in rows], ["80%", "77.5%"])

    def test_empty_snapshot_is_not_a_failed_read(self):
        self.assertEqual(self.rows({})[0][1], "unavailable")
        with self.assertRaises(ValueError):
            self.rows(None)

    def test_bad_rates(self):
        for value in (True, "82", float("inf"), float("nan"), -1):
            with self.assertRaises(ValueError):
                self.rows({"A": value})

    def test_bad_clock(self):
        for now in (99, 120.5):
            with self.assertRaises(ValueError):
                self.rows({"A": 80}, now)
