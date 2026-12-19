"""Export recent Binomo demo trades to CSV. Run directly for an offline example."""

import csv
import re
import sys


def read_page(payload):
    """Validate the complete page before updating a dashboard or CSV."""
    if payload is None:
        raise RuntimeError("Binomo trade history could not be retrieved.")
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), dict):
        raise ValueError("Expected a Binomo trade history response with a data object.")
    deals = payload["data"].get("standard_trade_deals")
    if not isinstance(deals, list):
        raise ValueError("Expected a list of standard_trade_deals.")

    rows = []
    for deal in deals:
        if not isinstance(deal, dict):
            raise ValueError("Expected a trade record.")
        pair = (deal.get("uuid"), deal.get("status"))
        for value in pair:
            if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._ -]*", value):
                raise ValueError("Expected a simple text trade ID and status.")
        rows.append(pair)
    return rows


def refresh_journal(api, previous):
    """Return a new demo journal. Keep older entries outside the latest page."""
    rows = read_page(api.get_deals_history(type_="demo"))
    return {**previous, **dict(rows)}


def write_history(payload, output):
    """Write one page in the order returned by the client."""
    rows = read_page(payload)
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["uuid", "status"])
    writer.writerows(rows)


def export_history(api, output):
    """Read the newest demo page from a connected TradingBots Binomo client."""
    payload = api.get_deals_history(type_="demo")
    write_history(payload, output)


if __name__ == "__main__":
    # Synthetic demo trades, newest first.
    sample = {
        "data": {
            "standard_trade_deals": [
                {"uuid": "demo-003", "status": "tie"},
                {"uuid": "demo-002", "status": "lost"},
                {"uuid": "demo-001", "status": "won"},
            ]
        }
    }
    write_history(sample, sys.stdout)
