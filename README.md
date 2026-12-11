# POCKET AI PRO — Live-data integration starter

This is a read-only starter app. It does not log in to Pocket Option and cannot place trades.

## Important provider caveat
Pocket Option does not publish an official developer API. This app uses the independent OTCharts API. OTCharts documentation currently describes free-tier limits inconsistently across pages; its API reference says the free tier has no live streaming and may be paused/return HTTP 402. This app uses the REST candles endpoint only and reports provider errors clearly. Verify your account's current entitlement with OTCharts before relying on it.

## Security
- Never put your API key in `static/index.html`.
- Never paste your API key into chat.
- Store it only as the server environment variable `OTCHARTS_API_KEY`.
- This backend keeps the key on the server and proxies a small, cached candle request to OTCharts.

## Run locally (Windows / macOS / Linux)
1. Install Python 3.10+.
2. Open a terminal in this folder.
3. Create a virtual environment (optional but recommended):
   - Windows: `py -m venv .venv` then `.venv\Scripts\activate`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
4. Install packages: `pip install -r requirements.txt`
5. Set your key in the terminal:
   - Windows PowerShell: `$env:OTCHARTS_API_KEY="your_key_here"`
   - macOS/Linux: `export OTCHARTS_API_KEY="your_key_here"`
6. Start: `uvicorn app:app --host 127.0.0.1 --port 8000`
7. Open `http://127.0.0.1:8000` in your browser.

For phone access, deploy the backend to a trusted HTTPS host and open its URL on Android/iPhone. Do not expose the local server to the public internet without HTTPS, access controls, and secret management.

## Free-tier instrument list in this starter
EURUSD_otc, GBPUSD_otc, USDJPY_otc, BTCUSD_otc, AUDUSD_otc. Gold is not included in the currently documented free Pocket Option instrument list.

## How it works
- Frontend calls your own `/api/candles` endpoint.
- Backend calls `https://otcharts.com/v1/candles` with `Authorization: Bearer ...`.
- The backend caches identical candle requests for 20 seconds to avoid unnecessary quota use.
- Indicator rules calculate RSI(14), EMA(9), EMA(21), and MACD(12,26). The displayed score is a heuristic, not a measured win probability or guarantee.

## Provider references
- https://otcharts.com/api
- https://otcharts.com/pocket-option-api
- https://github.com/otcharts/pocket-option-api
