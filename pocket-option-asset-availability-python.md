# Pocket Option asset availability in Python

Your watchlist shows an asset as closed, then open, then missing. Should it send a reopening alert? That depends on how quickly you want to react to a single reading. Here the dashboard waits for two consecutive open readings after a confirmed closure.

For a Python watchlist using your own demo account, the [TradingBots Pocket Option API](https://tradingbots.shop/product/pocket-option-api/) checks one exact symbol at a time. The alert rule below runs entirely on your side. You can try it with sample data before choosing a library.

## Try a watchlist that waits for confirmation

Download this repository as a ZIP and extract it. From the extracted folder, run [pocket_watchlist.py](pocket_watchlist.py) with Python 3.10 or later. The sample needs no account, network connection or third-party package.

```sh
python pocket_watchlist.py
```

```text
1 closed
2 open / waiting for confirmation
3 unknown
4 open
5 closed
6 open / waiting for confirmation
7 open / reopened
8 open
```

The first candidate disappears at reading 3. Reading 4 tells you the asset is open, but the gap makes the transition uncertain. Readings 5–7 form a complete sequence. Reading 8 keeps the open label without repeating the alert.

## Interpret the three possible readings

| Reading | Meaning in the watchlist | What the example does |
| --- | --- | --- |
| `True` | The exact symbol was marked open. | Confirm a reopening only after closed → open → open. |
| `False` | The symbol was found and marked closed. | Start watching for the next opening. |
| `None` | No matching symbol was found. | Show unknown and discard pending confirmation. |

For account data, follow the [Pocket Option Python guide](https://tradingbots.shop/pocket-option-api-python-guide/) to check a symbol with the independent, paid TradingBots client. Keep one ordered stream per account and exact symbol, including any OTC suffix. Never combine readings from different instruments to complete a sequence.

If a refresh fails, mark the last reading as stale and restart the sequence when the feed recovers. Omitting a failed poll entirely could make two readings appear consecutive. If a single transition is enough, compare the [two-snapshot reopening example](https://tradingbots.shop/developer-resources/#pocket-reopened). Waiting for confirmation delays the alert by one refresh and may miss a brief opening.

TradingBots publishes this offline example and sells the client separately. The script prints labels only. Use your own authorized account in line with platform terms and keep account data out of public issues.
