"""Run with python -m unittest -v. No network, account or third-party dependency."""

import unittest
from io import StringIO
from unittest.mock import Mock

from binomo_history import export_history, refresh_journal, write_history
from quotex_candles import export_candles, minute_gaps, write_candles


def page(*trades):
    return {"data": {"standard_trade_deals": [
        {"uuid": key, "status": status} for key, status in trades
    ]}}


def bar(time, close=102):
    return dict(time=time, open=100, high=105, low=99, close=close)


class JournalTests(unittest.TestCase):
    def test_refresh(self):
        client = Mock()
        client.get_deals_history.return_value = page(("demo-2", "won"), ("demo-3", "tie"))
        old = {"demo-1": "lost", "demo-2": "pending"}
        updated = refresh_journal(client, old)
        self.assertEqual(updated, {"demo-1": "lost", "demo-2": "won", "demo-3": "tie"})
        self.assertEqual(old["demo-2"], "pending")
        client.get_deals_history.assert_called_once_with(type_="demo")

    def test_empty_page(self):
        client = Mock()
        client.get_deals_history.return_value = page()
        out = StringIO()
        export_history(client, out)
        self.assertEqual(out.getvalue(), "uuid,status\n")

    def test_failed_request(self):
        with self.assertRaises(RuntimeError):
            write_history(None, StringIO())

    def test_bad_format_or_unsafe_text(self):
        for payload in ({}, {"data": {}}, page(("demo-1", "=1+1")), page(("@x", "won"))):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                write_history(payload, StringIO())


class CandleTests(unittest.TestCase):
    def test_overlap_and_order(self):
        out = StringIO()
        write_candles([bar(60), bar(0), bar(60, 103)], out)
        self.assertEqual(out.getvalue().splitlines(), [
            "time_utc,open,high,low,close",
            "1970-01-01T00:00:00+00:00,100,105,99,102",
            "1970-01-01T00:01:00+00:00,100,105,99,103",
        ])

    def test_minute_gaps(self):
        self.assertEqual(minute_gaps([bar(180), bar(0), bar(60), bar(60)]), [(60, 180)])
        self.assertEqual(minute_gaps([]), [])

    def test_practice_only(self):
        client = Mock()
        client.get_balance_mode.return_value = "REAL"
        with self.assertRaises(ValueError):
            export_candles(client, "DEMO", StringIO())
        client.get_candles_unlimited.assert_not_called()

    def test_short_response(self):
        client = Mock()
        client.get_balance_mode.return_value = "PRACTICE"
        client.get_candles_unlimited.return_value = [bar(60)]
        out = StringIO()
        export_candles(client, "DEMO", out)
        client.get_candles_unlimited.assert_called_once_with(
            "DEMO", end_from_time=None, num_candles=500, period=60)
        self.assertEqual(len(out.getvalue().splitlines()), 2)

    def test_invalid_prices(self):
        for price in (None, float("nan"), float("inf"), "=1+1"):
            with self.subTest(price=price), self.assertRaises(ValueError):
                write_candles([bar(0, price)], StringIO())
