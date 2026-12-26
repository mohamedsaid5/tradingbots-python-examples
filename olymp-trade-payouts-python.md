# Olymp Trade payout percentages in a Python dashboard

A payout table needs to answer two questions. What percentage did the platform report for this instrument? How long ago did the dashboard receive it? A value of zero, an absent instrument and a stale reading need different labels.

The [TradingBots Olymp Trade API](https://tradingbots.shop/product/olymptrade-api/) is an independent, paid Python library that can read a payout snapshot from your own demo account. Try the display logic offline before connecting a client.

## Watch a snapshot age

Download this repository as a ZIP and extract it. From the extracted folder, run [olymp_payout_board.py](olymp_payout_board.py) with Python 3.10 or later. It uses synthetic percentages and the standard library. No account or internet connection is needed.

```sh
python olymp_payout_board.py
```

```text
5s | EURUSD | 82%
5s | EURUSD_OTC | 0%
5s | GBPUSD | unavailable
31s | EURUSD | stale (last 82%)
31s | EURUSD_OTC | stale (last 0%)
31s | GBPUSD | unavailable
```

Both views use the same snapshot. The sample flags a value as stale once its age exceeds 30 seconds. That threshold is a display choice for this example. It says nothing about how often the platform updates a rate.

## Decide which label to display

| Observation | Display rule |
| --- | --- |
| A reported percentage, including zero | Show the number as a percentage. Keep regular and OTC symbols separate. |
| No figure for an instrument | Show unavailable. Do not substitute a zero or infer that the market is closed. |
| The last successful read is too old | Label the previous figure as stale and show its age. |
| The refresh failed | Keep the previous data and receipt time, and flag the failure immediately in your interface. |

The [Olymp Trade Python guide](https://tradingbots.shop/olymp-trade-api-python-guide/) explains how to read an instrument-to-percentage mapping with a connected demo client. Supply that mapping to `payout_rows`. Record `received_at` only on successful reads and use the same clock for `now`. The age measures time since receipt. It cannot establish when the platform last changed a figure.

To compare two successful snapshots, see [payout changes in percentage points](https://tradingbots.shop/developer-resources/#olymp-payout-changes). For example, a move from 82% to 85% is a change of three percentage points.

TradingBots publishes this example and sells the client separately. The sample displays illustrative values only and sends no orders. Use your own authorized account in line with platform terms. Keep real account data out of public issues.
