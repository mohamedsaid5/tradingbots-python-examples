# Quotex historical candles in Python: check the last five closed minutes

Your dashboard asked for five minutes of prices and received five rows. Is it ready to draw the chart? In this example, one row repeats a timestamp and one candle is still open. Only three rows belong on the chart.

For your own data, the [TradingBots Quotex API](https://tradingbots.shop/product/quotex-api/) is an independent, paid Python client that can request historical OHLC candles for a symbol in your practice session. You can check the time window offline first with the synthetic data below.

## Reproduce the missing minutes

Download this repository as a ZIP, extract it and run the example from its root with Python 3.10 or later. It uses only the standard library and the [public candle helper](quotex_candles.py). No login or purchase is needed.

```sh
python quotex_window.py
```

```text
Closed rows: 3
Closes: [101, 103, 102]
Missing UTC: ['00:00', '00:04']
```

At 00:05:30 UTC, the last five completed one-minute intervals started at 00:00 through 00:04. The 00:05 candle can still change.

| Start time in UTC | Close in the sample | Result |
| --- | --- | --- |
| 00:00 | Absent | Mark the missing first minute. |
| 00:01 | 101 | Keep it. |
| 00:02 | 102, then 103 | Keep the last observation in input order. |
| 00:03 | 102 | Keep it. |
| 00:04 | Absent | Mark the missing last minute. |
| 00:05 | 104 | Exclude the open minute. |

The three retained timestamps are exactly 60 seconds apart. A check that compares only neighboring rows would miss both gaps. [closed_window](quotex_window.py) builds the expected timestamps from the requested interval and compares them with the rows that actually arrived.

## Use the same check with historical data

1. Choose one symbol and one feed. Keep OTC and regular symbols separate.
2. Record the cutoff in Unix seconds **before** fetching fresh data. For an older chart, use the historical cutoff you intend to display.
3. Follow the [Quotex Python guide](https://tradingbots.shop/quotex-api-python-guide/#fetch-500-one-minute-candles) to request one-minute rows with a connected practice client. A request for 500 candles may return fewer distinct rows.
4. Pass those rows and the cutoff to the function. Plot the returned rows in UTC and leave missing intervals visible. If batches overlap, supply the newer observation last.

A minute boundary tells you that the interval has elapsed. It cannot prove the provider finalized a price. Check the market schedule and the actual history range before interpreting a gap. A failed request should leave the previous chart marked as stale.

## Need one five-minute candle instead?

Five rolling minutes can cross a five-minute boundary. To draw a single aligned bar, use [the closed five-minute candle example](https://tradingbots.shop/developer-resources/#five-minute-candles). In the sample above the 00:00–00:05 interval lacks two inputs, so skip the bar.

TradingBots publishes these examples and sells the client separately. The sample never connects to Quotex or submits trades. Use only an authorized account in line with platform terms. Never post session details in public issues.
