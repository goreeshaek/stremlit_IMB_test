"""
Streamlit version — self-contained Python reimplementation of the demo app.

Uses Open-Meteo (open-meteo.com) — completely free, no API key required.

Deployment:
  1. Push this repo to GitHub
  2. Go to share.streamlit.io → "New app" → select repo, branch main, file streamlit_app.py
  3. No secrets needed — Open-Meteo requires no API key

Local dev:
  pip install streamlit requests
  streamlit run streamlit_app.py
"""
from __future__ import annotations

import random
import time

import requests
import streamlit as st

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

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(page_title="Deploy Demo", page_icon="🎲", layout="centered")

st.title("Deploy Demo")
st.caption("Dice roller & live weather — running on Streamlit")

# ── Helper: dice face as unicode block ─────────────────────────────────────────
DICE_FACES = {1: "⚀", 2: "⚁", 3: "⚂", 4: "⚃", 5: "⚄", 6: "⚅"}


# ── Section 1: Dice Roller ─────────────────────────────────────────────────────
st.markdown("---")
st.subheader("🎲 Dice Roller")

if "dice" not in st.session_state:
    st.session_state.dice = None

col_btn, _ = st.columns([1, 3])
with col_btn:
    roll_label = "Roll Again" if st.session_state.dice else "Roll Dice"
    roll_clicked = st.button(roll_label, key="roll", use_container_width=True)

if roll_clicked:
    placeholder = st.empty()

    for _ in range(10):
        d1 = random.randint(1, 6)
        d2 = random.randint(1, 6)
        placeholder.markdown(
            f"<h1 style='text-align:center;letter-spacing:1rem'>"
            f"{DICE_FACES[d1]} {DICE_FACES[d2]}</h1>",
            unsafe_allow_html=True,
        )
        time.sleep(0.08)

    d1 = random.randint(1, 6)
    d2 = random.randint(1, 6)
    st.session_state.dice = (d1, d2)
    placeholder.empty()

if st.session_state.dice:
    d1, d2 = st.session_state.dice
    st.markdown(
        f"<h1 style='text-align:center;letter-spacing:1rem'>"
        f"{DICE_FACES[d1]} {DICE_FACES[d2]}</h1>",
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Die 1", d1)
    c2.metric("Die 2", d2)
    c3.metric("Sum", d1 + d2)


# ── Section 2: City Weather ────────────────────────────────────────────────────
st.markdown("---")
st.subheader("🌡️ City Weather")


def fetch_weather(city: str) -> dict | None:
    try:
        geo = requests.get(
            GEO_URL,
            params={"name": city, "count": 1, "language": "en", "format": "json"},
            timeout=8,
        ).json()
    except requests.RequestException as exc:
        st.error(f"Geocoding error: {exc}")
        return None

    results = geo.get("results") or []
    if not results:
        st.error(f'City "{city}" not found.')
        return None

    loc = results[0]
    try:
        wx = requests.get(
            WEATHER_URL,
            params={
                "latitude": loc["latitude"],
                "longitude": loc["longitude"],
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code",
                "timezone": "auto",
            },
            timeout=8,
        ).json()
    except requests.RequestException as exc:
        st.error(f"Weather fetch error: {exc}")
        return None

    cur = wx["current"]
    code = cur.get("weather_code", 0)
    return {
        "city": loc["name"],
        "country": loc.get("country", ""),
        "temp_c": cur["temperature_2m"],
        "feels_like_c": cur["apparent_temperature"],
        "humidity": cur["relative_humidity_2m"],
        "description": WMO_DESCRIPTIONS.get(code, f"weather code {code}"),
    }


with st.form("weather_form"):
    city_input = st.text_input("City name", placeholder="e.g. Ljubljana")
    submitted = st.form_submit_button("Get Temperature")

if submitted and city_input.strip():
    with st.spinner("Fetching weather…"):
        data = fetch_weather(city_input.strip())
    if data:
        temp_f = data["temp_c"] * 9 / 5 + 32
        st.markdown(f"### {data['city']}, {data['country']}")
        col_c, col_f = st.columns(2)
        col_c.metric("Temperature (°C)", f"{data['temp_c']:.1f} °C")
        col_f.metric("Temperature (°F)", f"{temp_f:.1f} °F")
        col_fl, col_hum = st.columns(2)
        col_fl.metric("Feels like", f"{data['feels_like_c']:.1f} °C")
        col_hum.metric("Humidity", f"{data['humidity']} %")
        st.caption(data["description"].capitalize())
