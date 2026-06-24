"""
FastAPI backend for local dev and VPS deployment.

Run:  uvicorn api.server:app --reload --port 8000
Vite dev server proxies /api/* here (see vite.config.js).
"""
from __future__ import annotations

import os
from urllib.parse import urlencode
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
import json

from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

OWM_BASE = "https://api.openweathermap.org/data/2.5/weather"


@app.get("/api/weather")
def weather(city: str = Query(..., min_length=1)):
    api_key = os.environ.get("OPENWEATHER_API_KEY", "")
    if not api_key:
        return JSONResponse({"error": "Server is missing API key."}, status_code=500)

    qs = urlencode({"q": city, "appid": api_key, "units": "metric"})
    url = f"{OWM_BASE}?{qs}"

    try:
        with urlopen(url, timeout=8) as resp:
            raw = json.loads(resp.read())
    except HTTPError as exc:
        if exc.code == 404:
            return JSONResponse({"error": f'City "{city}" not found.'}, status_code=404)
        if exc.code == 401:
            return JSONResponse({"error": "Invalid API key."}, status_code=500)
        return JSONResponse({"error": f"Weather API error {exc.code}."}, status_code=502)
    except URLError:
        return JSONResponse({"error": "Could not reach weather service."}, status_code=502)

    return {
        "city": raw["name"],
        "country": raw["sys"]["country"],
        "temp_c": raw["main"]["temp"],
        "feels_like_c": raw["main"]["feels_like"],
        "humidity": raw["main"]["humidity"],
        "description": raw["weather"][0]["description"],
    }
