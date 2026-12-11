import os
import time
from typing import Dict, Any
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import httpx

API_KEY = os.getenv("OTCHARTS_API_KEY", "").strip()
BASE_URL = "https://otcharts.com"
ALLOWED = {"EURUSD_otc", "GBPUSD_otc", "USDJPY_otc", "BTCUSD_otc", "AUDUSD_otc"}
cache: Dict[str, tuple[float, Any]] = {}
CACHE_SECONDS = 20

app = FastAPI(title="Pocket AI Pro — Read-only market data demo")

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/api/status")
def status():
    return {
        "configured": bool(API_KEY),
        "mode": "read-only",
        "provider": "OTCharts",
        "note": "Not an official Pocket Option API. No trades are placed."
    }

@app.get("/api/candles")
async def candles(
    symbol: str = Query("EURUSD_otc"),
    tf: int = Query(60, ge=60, le=300),
    limit: int = Query(100, ge=30, le=200)
):
    if symbol not in ALLOWED:
        raise HTTPException(400, "This symbol is not in the currently listed free Pocket Option instrument set.")
    if tf not in (60, 300):
        raise HTTPException(400, "Timeframe must be 60 or 300 seconds.")
    if not API_KEY:
        raise HTTPException(503, "Server API key is not configured. Set OTCHARTS_API_KEY on the server.")
    key = f"{symbol}:{tf}:{limit}"
    now = time.time()
    if key in cache and now - cache[key][0] < CACHE_SECONDS:
        return {**cache[key][1], "cached": True}
    params = {"venue": "otc", "symbol": symbol, "tf": tf, "limit": limit}
    headers = {"Authorization": f"Bearer {API_KEY}"}
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(f"{BASE_URL}/v1/candles", params=params, headers=headers)
    except httpx.RequestError:
        raise HTTPException(502, "Could not reach the market-data provider. Try again later.")
    if response.status_code == 402:
        raise HTTPException(402, "The provider reports that this plan/key cannot access the API right now. Check OTCharts account status or contact its support; do not assume the free tier is active.")
    if response.status_code in (401, 403):
        raise HTTPException(response.status_code, "Provider rejected the API key or plan permissions. Check the key on the provider account page.")
    if response.status_code >= 400:
        raise HTTPException(502, f"Market-data provider returned HTTP {response.status_code}.")
    try:
        data = response.json()
    except ValueError:
        raise HTTPException(502, "Provider returned an unreadable response.")
    if not isinstance(data, dict) or not isinstance(data.get("candles"), list):
        raise HTTPException(502, "Provider response did not contain a candles list.")
    result = {"candles": data["candles"], "symbol": symbol, "timeframe_seconds": tf, "source": "OTCharts / Pocket Option OTC feed", "cached": False}
    cache[key] = (now, result)
    return result

app.mount("/static", StaticFiles(directory="static"), name="static")
