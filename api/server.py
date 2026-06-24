"""
FastAPI backend for local dev and VPS deployment.

Run:  uvicorn api.server:app --reload --port 8000
Vite dev server proxies /api/* here (see vite.config.js).

Uses Open-Meteo (open-meteo.com) — completely free, no API key required.
Geocoding: geocoding-api.open-meteo.com  →  lat/lon from city name
Weather:   api.open-meteo.com            →  current conditions
"""
from __future__ import annotations

import json
from urllib.parse import urlencode
from urllib.request import urlopen
from urllib.error import URLError

from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

WMO_DESCRIPTIONS = {
    0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast",
    45: "fog", 48: "icy fog",
    51: "light drizzle", 53: "moderate drizzle", 55: "dense drizzle",
    61: "slight rain", 63: "moderate rain", 65: "heavy rain",
    71: "slight snow", 73: "moderate snow", 75: "heavy snow",
    77: "snow grains",
    80: "slight showers", 81: "moderate showers", 82: "violent showers",
    85: "slight snow showers", 86: "heavy snow showers",
    95: "thunderstorm", 96: "thunderstorm with hail", 99: "thunderstorm with heavy hail",
}


def _fetch(url: str) -> dict:
    with urlopen(url, timeout=8) as resp:
        return json.loads(resp.read())


@app.get("/api/weather")
def weather(city: str = Query(..., min_length=1)):
    try:
        geo = _fetch(f"{GEO_URL}?{urlencode({'name': city, 'count': 1, 'language': 'en', 'format': 'json'})}")
    except URLError:
        return JSONResponse({"error": "Could not reach geocoding service."}, status_code=502)

    results = geo.get("results") or []
    if not results:
        return JSONResponse({"error": f'City "{city}" not found.'}, status_code=404)

    loc = results[0]
    lat, lon = loc["latitude"], loc["longitude"]
    city_name = loc["name"]
    country = loc.get("country", "")

    params = urlencode({
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code",
        "timezone": "auto",
    })
    try:
        wx = _fetch(f"{WEATHER_URL}?{params}")
    except URLError:
        return JSONResponse({"error": "Could not reach weather service."}, status_code=502)

    cur = wx["current"]
    code = cur.get("weather_code", 0)
    return {
        "city": city_name,
        "country": country,
        "temp_c": cur["temperature_2m"],
        "feels_like_c": cur["apparent_temperature"],
        "humidity": cur["relative_humidity_2m"],
        "description": WMO_DESCRIPTIONS.get(code, f"weather code {code}"),
    }
