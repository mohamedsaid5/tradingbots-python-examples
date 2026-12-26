"""Offline Olymp Trade payout display. Times are integer seconds on one clock."""

from math import isfinite


def payout_rows(symbols, rates, *, received_at, now, max_age):
    """Use the last successful snapshot and its original receipt time."""
    if any(type(t) is not int for t in (received_at, now, max_age)):
        raise ValueError("Use integer seconds.")
    if now < received_at or max_age < 0:
        raise ValueError("Invalid snapshot time or age limit.")
    if not isinstance(rates, dict):
        raise ValueError("Keep the last successful snapshot on a failed read.")
    age = now - received_at
    result = []
    for symbol in dict.fromkeys(symbols):
        value = rates.get(symbol)
        if value is None:
            result.append((symbol, "unavailable", age))
            continue
        if type(value) not in (float, int) or not isfinite(value) or value < 0:
            raise ValueError("Use a finite, nonnegative percentage.")
        label = f"{value}%" if age <= max_age else f"stale (last {value}%)"
        result.append((symbol, label, age))
    return result


if __name__ == "__main__":
    watchlist = ["EURUSD", "EURUSD_OTC", "GBPUSD"]
    sample = {"EURUSD": 82, "EURUSD_OTC": 0}
    for tick in (105, 131):
        for name, display, age in payout_rows(
            watchlist, sample, received_at=100, now=tick, max_age=30
        ):
            print(f"{age}s | {name} | {display}")
