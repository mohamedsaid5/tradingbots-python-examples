"""Offline Binomo journal example. Only use one account per Journal."""

from binomo_history import read_page


class Journal:
    def __init__(self):
        self.latest_request = 0
        self.last_success = None
        self.trades = {}

    def apply(self, request_id, payload):
        """Assign increasing IDs when starting requests, before responses arrive."""
        if type(request_id) is not int or request_id < 1:
            raise ValueError("Use positive integer request IDs.")
        if request_id <= self.latest_request:
            return "ignored"
        self.latest_request = request_id
        if payload is None:
            return "failed"
        try:
            rows = read_page(payload)
        except ValueError:
            return "invalid"
        page = {}
        for trade, status in rows:
            if trade in page and page[trade] != status:
                return "conflict"
            page[trade] = status
        self.trades.update(page)
        self.last_success = request_id
        return "updated" if page else "empty"


if __name__ == "__main__":
    def sample(*pairs):
        return {"data": {"standard_trade_deals": [
            {"uuid": key, "status": status} for key, status in pairs
        ]}}

    journal = Journal()
    for number, payload in [
        (1, sample(("demo-1", "pending"))),
        (3, sample(("demo-1", "won"), ("demo-2", "tie"))),
        (2, sample(("demo-1", "pending"))),
        (4, None),
        (5, sample()),
    ]:
        result = journal.apply(number, payload)
        print(number, result, journal.last_success, len(journal.trades),
              journal.trades["demo-1"])
