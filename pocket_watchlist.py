"""Offline Pocket Option example. Read one symbol's observations in time order."""


def watch(flags):
    """Emit one alert for each closed, open, open sequence."""
    previous = None
    pending = False
    for flag in flags:
        if flag is not None and type(flag) is not bool:
            raise ValueError("Use True, False or None for each reading.")
        if flag is None:
            label = "unknown"
        elif flag is False:
            label = "closed"
        elif pending:
            label = "open / reopened"
        elif previous is False:
            label = "open / waiting for confirmation"
        else:
            label = "open"
        pending = previous is False and flag is True
        previous = flag
        yield label


if __name__ == "__main__":
    readings = [False, True, None, True, False, True, True, True]
    for number, state in enumerate(watch(readings), 1):
        print(number, state)
