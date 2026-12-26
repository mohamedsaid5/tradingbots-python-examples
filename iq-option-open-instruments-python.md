# Which IQ Option instruments are open? A Python watchlist by market

An instrument can be open in one market and closed in another. If a dashboard stores a single flag for EURUSD, the last market processed can overwrite the others. Instead, build a separate list for each market from the same snapshot.

The [TradingBots IQ Option API (Pro)](https://tradingbots.shop/product/iq-option-api/) is an independent, paid Python library that can read availability for your practice account. The offline example below shows how to display the result for binary, turbo and digital instruments.

## Try two symbols across three markets

Download this repository as a ZIP and extract it. From the extracted folder, run [iq_watchlist.py](iq_watchlist.py) with Python 3.10 or later. It uses synthetic data and the standard library. No account or internet access is needed.

```sh
python iq_watchlist.py
```

```text
binary open=EURUSD closed=GBPUSD unknown=-
turbo open=GBPUSD closed=EURUSD unknown=-
digital open=GBPUSD closed=- unknown=EURUSD
```

A dash means the group is empty. To populate a digital watchlist from this sample, show GBPUSD in the open list and EURUSD in the unknown list. The binary reading for EURUSD cannot fill in the missing digital reading.

## Choose the view your dashboard needs

| Dashboard question | Where to look |
| --- | --- |
| Which symbols in my watchlist are open for turbo? | `report["turbo"]["open"]` |
| Which ones were explicitly marked closed for binary? | `report["binary"]["closed"]` |
| Which digital listings still need checking? | `report["digital"]["unknown"]` |

The example checks only the symbols you pass in. It keeps the first occurrence of each exact name. Only boolean flags count as known states. An absent market, a missing instrument or an ambiguous value stays unknown. A failed or empty snapshot raises an error so the caller can mark the previous display as stale.

## Apply it to a practice account

Follow the [IQ Option Python guide](https://tradingbots.shop/iq-option-api-python-guide/) for the connected client. Pass one successful snapshot and your instrument names to `group_watchlist`. Read it outside the display loop and keep its timestamp visible. A polling interval alone does not tell you how fresh the data is.

For alerts between refreshes, see [how to compare IQ Option market changes](https://tradingbots.shop/developer-resources/#iq-market-changes). Keep the market type with every symbol when comparing snapshots.

TradingBots publishes this example and sells the client separately. The sample never connects to IQ Option or places orders. Use only an authorized account in line with platform terms. Keep account details private.
