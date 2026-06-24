"""
Streamlit version — self-contained Python reimplementation of the demo app.

Deployment:
  1. Push this repo to GitHub
  2. Go to share.streamlit.io → "New app" → select repo, branch main, file streamlit_app.py
  3. In "Advanced settings → Secrets" add:
       OPENWEATHER_API_KEY = "your_key_here"

Local dev:
  pip install streamlit requests python-dotenv
  cp .env.example .env   # fill in the key
  streamlit run streamlit_app.py
"""
from __future__ import annotations

import os
import random
import time

import requests
import streamlit as st

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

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

    # Animate by cycling random faces
    for _ in range(10):
        d1 = random.randint(1, 6)
        d2 = random.randint(1, 6)
        placeholder.markdown(
            f"<h1 style='text-align:center;letter-spacing:1rem'>"
            f"{DICE_FACES[d1]} {DICE_FACES[d2]}</h1>",
            unsafe_allow_html=True,
        )
        time.sleep(0.08)

    # Final result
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

OWM_BASE = "https://api.openweathermap.org/data/2.5/weather"


def get_api_key() -> str:
    # Streamlit Cloud stores secrets here; local dev falls back to env
    try:
        return st.secrets["OPENWEATHER_API_KEY"]
    except (KeyError, FileNotFoundError):
        return os.environ.get("OPENWEATHER_API_KEY", "")


def fetch_weather(city: str) -> dict | None:
    api_key = get_api_key()
    if not api_key:
        st.error("No API key found. Set OPENWEATHER_API_KEY in secrets or .env.")
        return None
    try:
        resp = requests.get(
            OWM_BASE,
            params={"q": city, "appid": api_key, "units": "metric"},
            timeout=8,
        )
        if resp.status_code == 404:
            st.error(f'City "{city}" not found.')
            return None
        if resp.status_code == 401:
            st.error("Invalid API key.")
            return None
        resp.raise_for_status()
        raw = resp.json()
        return {
            "city": raw["name"],
            "country": raw["sys"]["country"],
            "temp_c": raw["main"]["temp"],
            "feels_like_c": raw["main"]["feels_like"],
            "humidity": raw["main"]["humidity"],
            "description": raw["weather"][0]["description"],
        }
    except requests.RequestException as exc:
        st.error(f"Network error: {exc}")
        return None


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
