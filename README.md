# Python dashboard examples for five trading platforms

Try a watchlist, a payout board, a trade journal or a candle chart with synthetic data. TradingBots publishes these examples and sells the independent Python clients separately. All five examples run offline without a purchase. The scripts shown here read or display data only.

| Dashboard task | Example | Setup and limits | Paid Python client |
| --- | --- | --- | --- |
| Read recent Binomo trades and update their status | [binomo_history.py](binomo_history.py) | [Binomo trade history guide](https://tradingbots.shop/binomo-api-python-guide/) | [Binomo API](https://tradingbots.shop/product/binomo-api/) |
| Turn Quotex OHLC candles into ordered UTC chart rows | [quotex_candles.py](quotex_candles.py) | [Quotex historical candles guide](https://tradingbots.shop/quotex-api-python-guide/) | [Quotex API](https://tradingbots.shop/product/quotex-api/) |
| Check whether a Pocket Option asset has reopened | [pocket_watchlist.py](pocket_watchlist.py) | [Pocket Option guide](https://tradingbots.shop/pocket-option-api-python-guide/) | [Pocket Option API](https://tradingbots.shop/product/pocket-option-api/) |
| List open IQ Option instruments by market | [iq_watchlist.py](iq_watchlist.py) | [IQ Option guide](https://tradingbots.shop/iq-option-api-python-guide/) | [IQ Option API (Pro)](https://tradingbots.shop/product/iq-option-api/) |
| Show Olymp Trade payout percentages and their age | [olymp_payout_board.py](olymp_payout_board.py) | [Olymp Trade guide](https://tradingbots.shop/olymp-trade-api-python-guide/) | [Olymp Trade API](https://tradingbots.shop/product/olymptrade-api/) |

## Check your dashboard before connecting an account

- [Binomo trade history in Python](binomo-trade-history-python.md) shows how to keep a late response from replacing a newer trade status. Try the failed and empty page cases side by side.
- [Quotex historical candles in Python](quotex-historical-candles-python.md) shows why five rows can contain just three closed minutes. Check both ends of the requested window before plotting.
- [Pocket Option asset availability in Python](pocket-option-asset-availability-python.md) shows when a missing reading should cancel a pending alert.
- [Open IQ Option instruments in Python](iq-option-open-instruments-python.md) groups each watchlist by binary, turbo and digital availability.
- [Olymp Trade payouts in Python](olymp-trade-payouts-python.md) keeps a reported zero visible and labels older values as stale.

See the [Python API comparison](https://tradingbots.shop/python-apis/) for other supported brokers.

## Try the examples offline

Download the repository as a ZIP and extract it. In the extracted folder, use Python 3.10 or later. The examples and tests use only the Python standard library. They run without an account, a purchase or a network connection.

```sh
python quotex_candles.py
python binomo_history.py
python pocket_watchlist.py
python iq_watchlist.py
python olymp_payout_board.py
python -m unittest -v
```

The three watchlist and payout scripts work on sample inputs only. The Binomo and Quotex exporters also accept a connected demo client in your own application. The tests cover [CSV exports](test_examples.py), [journal and candle checks](test_dashboard_checks.py) and [watchlists and payouts](test_watchlists.py).

## How do I get historical Quotex candles in Python?

The [TradingBots Quotex API](https://tradingbots.shop/product/quotex-api/#historical-candles-python) reads OHLC candles through a connected Quotex client. Use `get_candles` for a single batch. For a longer series, [export_candles](quotex_candles.py) calls `get_candles_unlimited(asset, end_from_time=None, num_candles=500, period=60)`. It requests 500 one-minute candles in batches. The available history can be shorter.

The sample includes four rows from overlapping batches. The script keeps the last row for each Unix timestamp, sorts by time and converts seconds to UTC. The chart gets three distinct points. For one-minute data, `minute_gaps(candles)` returns pairs of timestamps more than 60 seconds apart. Check the symbol and trading hours before interpreting a gap.

```csv
time_utc,open,high,low,close
2025-01-01T00:00:00+00:00,100,103,99,102
2025-01-01T00:01:00+00:00,102,104,101,103
2025-01-01T00:02:00+00:00,103,105,102,104
```

To read your own data, use the connected client from the [Quotex setup guide](https://www.youtube.com/watch?v=5U-Dyvj8hYk) in `PRACTICE` mode. Pass an asset symbol available in your session.

```python
import sys
from quotex_candles import export_candles

export_candles(quotex_client, asset, sys.stdout)
```

## How do I read my Binomo trade history in Python?

The [TradingBots Binomo API](https://tradingbots.shop/product/binomo-api/#python-trade-history) reads account trades with `get_deals_history(type_="demo")`. [export_history](binomo_history.py) takes the `uuid` and `status` of each trade in `data.standard_trade_deals`. Use the ID to match a trade across dashboard refreshes.

```csv
uuid,status
demo-003,tie
demo-002,lost
demo-001,won
```

This example requests the newest page only. Older pages require a `batch_key` cursor. An empty list produces a header with zero trades. If the client returns `None`, the script raises an error so the dashboard can distinguish a failed refresh from an empty history. The CSV example accepts simple text IDs and statuses and numeric OHLC values. Check the response format if validation fails.

With your connected client from the [Binomo setup guide](https://www.youtube.com/watch?v=wvieRhW3Isk), run the following in your Python application.

```python
import sys
from binomo_history import export_history

export_history(binomo_client, sys.stdout)
```

For a dashboard that refreshes without a manual CSV import, keep a separate journal for each account. Initialize it once and assign the new result only after a successful read. Trades outside the newest page stay in the journal. Load older pages separately to cover any earlier period you need.

```python
from binomo_history import refresh_journal

journal = {}
journal = refresh_journal(binomo_client, journal)
```

## Account access

TradingBots is an independent provider. Each paid TradingBots Python library is sold separately. The sample files contain no broker client or login code. Use your own authorized account and follow your platform's terms. Keep session data and account exports private. Never paste account details in an issue.
