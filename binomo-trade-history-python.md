# Binomo trade history in Python: keep the latest status in your dashboard

A trade changes from `pending` to `won`. A slow refresh arrives a second later and changes it back. The problem is the order in which the dashboard received two snapshots. Matching the trade ID alone cannot tell you which snapshot to trust.

For a Python dashboard connected to your own Binomo demo account, the [TradingBots Binomo API](https://tradingbots.shop/product/binomo-api/) can read the latest page of trades. The free example below starts with synthetic pages so you can test the refresh logic before choosing a client.

## Reproduce the late response

Download this repository as a ZIP, extract it and run the following from its root with Python 3.10 or later. No account, installation of a broker library or network access is needed to run the example.

```sh
python binomo_refresh.py
```

Each line shows the request number, the outcome, the last successful request, the number of saved trades and the status of `demo-1`.

```text
1 updated 1 1 pending
3 updated 3 2 won
2 ignored 3 2 won
4 failed 3 2 won
5 empty 5 2 won
```

Notice that requests 4 and 5 both leave two trades on screen. Only request 5 advances the last successful read. A dashboard can now show an error for request 4 without telling the user that their history disappeared.

## Decide what to keep

[Journal.apply](binomo_refresh.py) handles one account in memory. Assign each request a higher number when it starts. Apply the responses one at a time, in arrival order.

| Incoming page | Dashboard behavior |
| --- | --- |
| Valid rows with the same trade ID as a previous page | Update that trade and keep older trades outside the page. |
| An older or repeated request | Ignore it, even if the newest attempt failed. Retry with a new number. |
| An empty list of deals | Mark the read as successful and keep the journal. |
| A failed read or malformed page | Keep the last successful read and flag the error. |
| Two different statuses for one ID in the same page | Reject the whole page and request a fresh snapshot. |

The numbers describe the order of your requests. They cannot establish when the broker last updated a record. The example assumes that later requests should take priority. For a simple dashboard, letting one refresh finish before starting the next avoids this race.

## Can I use my own trade history without importing CSV?

Yes, for the connected demo workflow described in the [Binomo Python guide](https://tradingbots.shop/binomo-api-python-guide/). The paid client reads the newest page. The [public page reader](binomo_history.py) extracts trade IDs and statuses. Pass that page to the journal instead of the sample. An older date range requires additional pages. Verify the oldest trade you received before labeling a report complete.

If you already have an export, you can work from that file without a client. For a dashboard that alerts you only when a status changes, see [compare two Binomo journal snapshots](https://tradingbots.shop/developer-resources/#binomo-journal).

TradingBots publishes this example and sells the independent Python client separately. The sample does not connect to Binomo or place orders. Use only an authorized account in line with platform terms. Keep account exports and credentials out of public issues.
