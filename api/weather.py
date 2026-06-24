"""
Vercel Python serverless function — /api/weather?city=<name>

Proxies OpenWeatherMap so the API key stays server-side.
Set OPENWEATHER_API_KEY in Vercel Environment Variables.
"""
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, urlencode
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
import json
import os


OWM_BASE = "https://api.openweathermap.org/data/2.5/weather"


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        city = (params.get("city") or [""])[0].strip()

        if not city:
            self._send(400, {"error": "Missing city parameter."})
            return

        api_key = os.environ.get("OPENWEATHER_API_KEY", "")
        if not api_key:
            self._send(500, {"error": "Server is missing the API key configuration."})
            return

        qs = urlencode({"q": city, "appid": api_key, "units": "metric"})
        url = f"{OWM_BASE}?{qs}"

        try:
            with urlopen(url, timeout=8) as resp:
                raw = json.loads(resp.read())
        except HTTPError as exc:
            if exc.code == 404:
                self._send(404, {"error": f'City "{city}" not found.'})
            elif exc.code == 401:
                self._send(500, {"error": "Invalid API key."})
            else:
                self._send(502, {"error": f"Weather API error {exc.code}."})
            return
        except URLError:
            self._send(502, {"error": "Could not reach weather service."})
            return

        payload = {
            "city": raw["name"],
            "country": raw["sys"]["country"],
            "temp_c": raw["main"]["temp"],
            "feels_like_c": raw["main"]["feels_like"],
            "humidity": raw["main"]["humidity"],
            "description": raw["weather"][0]["description"],
        }
        self._send(200, payload)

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
