"""Check coverage of a closed one-minute window for one Quotex symbol."""

from datetime import datetime, timezone

from quotex_candles import chart_rows


def closed_window(candles, *, as_of, minutes=5):
    """Return UTC rows in [start, end) and every absent minute start."""
    if type(as_of) is not int or type(minutes) is not int or minutes < 1:
        raise ValueError("Use integer Unix seconds and a positive minute count.")
    end = as_of - as_of % 60
    start = end - 60 * minutes
    present = {}
    for row in chart_rows(candles):
        t, o, h, low, close = row
        if t % 60:
            raise ValueError("Expected minute starts in Unix seconds.")
        if start <= t < end:
            if not low <= min(o, close) <= max(o, close) <= h:
                raise ValueError("Inconsistent OHLC prices.")
            present[int(t)] = row
    missing = [t for t in range(start, end, 60) if t not in present]
    return list(present.values()), missing


if __name__ == "__main__":
    base = 1735689600  # 2025-01-01 00:00 UTC
    sample = [
        dict(time=base + m * 60, open=100, high=104, low=99, close=c)
        for m, c in [(3, 102), (1, 101), (2, 102), (2, 103), (5, 104)]
    ]
    rows, gaps = closed_window(sample, as_of=base + 330)
    print("Closed rows:", len(rows))
    print("Closes:", [row[-1] for row in rows])
    print("Missing UTC:", [datetime.fromtimestamp(t, timezone.utc).strftime("%H:%M")
                           for t in gaps])
