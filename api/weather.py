"""
Vercel Python serverless function — /api/weather?city=<name>

Uses Open-Meteo (open-meteo.com) — completely free, no API key required.
No environment variables needed.
"""
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, urlencode
from urllib.request import urlopen
from urllib.error import URLError
import json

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


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        city = (params.get("city") or [""])[0].strip()

        if not city:
            self._send(400, {"error": "Missing city parameter."})
            return

        try:
            geo = _fetch(f"{GEO_URL}?{urlencode({'name': city, 'count': 1, 'language': 'en', 'format': 'json'})}")
        except URLError:
            self._send(502, {"error": "Could not reach geocoding service."})
            return

        results = geo.get("results") or []
        if not results:
            self._send(404, {"error": f'City "{city}" not found.'})
            return

        loc = results[0]
        lat, lon = loc["latitude"], loc["longitude"]
        city_name = loc["name"]
        country = loc.get("country", "")

        wx_params = urlencode({
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code",
            "timezone": "auto",
        })
        try:
            wx = _fetch(f"{WEATHER_URL}?{wx_params}")
        except URLError:
            self._send(502, {"error": "Could not reach weather service."})
            return

        cur = wx["current"]
        code = cur.get("weather_code", 0)
        self._send(200, {
            "city": city_name,
            "country": country,
            "temp_c": cur["temperature_2m"],
            "feels_like_c": cur["apparent_temperature"],
            "humidity": cur["relative_humidity_2m"],
            "description": WMO_DESCRIPTIONS.get(code, f"weather code {code}"),
        })

    def _send(self, status: int, body: dict):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass
