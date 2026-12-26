"""Offline IQ Option example. Group a watchlist by market and availability."""


def group_watchlist(snapshot, symbols):
    """Use one snapshot. Missing or ambiguous flags stay unknown."""
    if not isinstance(snapshot, dict) or not snapshot:
        raise ValueError("No snapshot. Mark the previous reading as stale.")
    names = list(dict.fromkeys(symbols))
    if any(not isinstance(s, str) or not s.strip() for s in names):
        raise ValueError("Use nonempty instrument names.")
    output = {}
    for market in ("binary", "turbo", "digital"):
        records = snapshot.get(market)
        groups = {"open": [], "closed": [], "unknown": []}
        for name in names:
            row = records.get(name) if isinstance(records, dict) else None
            flag = row.get("open") if isinstance(row, dict) else None
            state = "unknown"
            if flag is True:
                state = "open"
            elif flag is False:
                state = "closed"
            groups[state].append(name)
        output[market] = groups
    return output


if __name__ == "__main__":
    sample = {
        "binary": {"EURUSD": {"open": True}, "GBPUSD": {"open": False}},
        "turbo": {"EURUSD": {"open": False}, "GBPUSD": {"open": True}},
        "digital": {"GBPUSD": {"open": True}},
    }
    report = group_watchlist(sample, ["EURUSD", "GBPUSD"])
    for market, groups in report.items():
        fields = [key + "=" + (",".join(names) or "-") for key, names in groups.items()]
        print(market, *fields)
