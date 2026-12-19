"""Export historical Quotex candles to CSV. Run directly for an offline example."""

import csv
import math
import sys
from datetime import datetime, timezone


def chart_rows(candles):
    """Validate and sort OHLC rows. The last observation wins on overlap."""
    if not isinstance(candles, list):
        raise ValueError("Expected a list of Quotex candles.")

    by_time = {}
    for candle in candles:
        if not isinstance(candle, dict):
            raise ValueError("Expected a candle record.")
        timestamp = candle.get("time")
        values = tuple(candle.get(k) for k in ("open", "high", "low", "close"))
        if any(type(x) not in (int, float) or not math.isfinite(x)
               for x in (timestamp, *values)):
            raise ValueError("Expected finite numbers for Unix seconds and OHLC.")
        by_time[timestamp] = values
    return [(t, *by_time[t]) for t in sorted(by_time)]


def minute_gaps(candles):
    """Return pairs of timestamps more than one minute apart, in Unix seconds."""
    times = [row[0] for row in chart_rows(candles)]
    return [(a, b) for a, b in zip(times, times[1:]) if b - a > 60]


def write_candles(candles, output):
    """Output one UTC row per timestamp without filling gaps."""
    rows = chart_rows(candles)

    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["time_utc", "open", "high", "low", "close"])
    for timestamp, *values in rows:
        time_utc = datetime.fromtimestamp(timestamp, timezone.utc).isoformat()
        writer.writerow([time_utc, *values])


def export_candles(api, asset, output):
    """Read up to 500 one-minute candles from a connected TradingBots Quotex client."""
    if api.get_balance_mode() != "PRACTICE":
        raise ValueError("Connect a Quotex client in PRACTICE mode first.")
    candles = api.get_candles_unlimited(
        asset, end_from_time=None, num_candles=500, period=60
    )
    write_candles(candles, output)


if __name__ == "__main__":
    # Synthetic batches overlap at 00:01 UTC and arrive out of order.
    sample = [
        {"time": 1735689660, "open": 102, "high": 104, "low": 101, "close": 103},
        {"time": 1735689720, "open": 103, "high": 105, "low": 102, "close": 104},
        {"time": 1735689600, "open": 100, "high": 103, "low": 99, "close": 102},
        {"time": 1735689660, "open": 102, "high": 104, "low": 101, "close": 103},
    ]
    write_candles(sample, sys.stdout)
