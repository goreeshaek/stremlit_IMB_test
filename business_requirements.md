# Business Requirements — Multi-Platform Deployment Demo

## Purpose

This project serves as a hands-on sandbox for comparing how different hosting platforms
(Vercel, Streamlit Cloud, VPS/nginx) handle the same application. The app itself is
intentionally simple so the focus stays on the deployment mechanics.

## Application Features

### 1. Dice Roller
- User presses "Roll Dice" button
- Two dice animate (spinning/rotating) for ~1.5 seconds
- Each die independently resolves to a value between 1 and 6
- After animation: display each die face with pips, individual values, and their sum
- "Roll Again" button to repeat

### 2. City Weather
- Text input for city name
- Submit on Enter key or "Get Temperature" button click
- Fetches current temperature from OpenWeatherMap API (free tier)
- Displays temperature in both °C and °F, plus a description (e.g. "partly cloudy")
- Shows an error if the city is not found

## Tech Stack

| Layer     | Technology          | Notes                              |
|-----------|---------------------|------------------------------------|
| Frontend  | React (Vite)        | Single-page app                    |
| Backend   | Python              | Serverless function on Vercel      |
| Weather   | OpenWeatherMap API  | Free tier, 1 000 calls/day         |
| Alt. full-stack | Streamlit     | Pure Python, no separate frontend  |

## Deployment Targets

### A — Vercel (primary)
- React frontend auto-built by Vercel from this repo
- `/api/weather.py` deployed as a Python serverless function
- API key stored as a Vercel Environment Variable (never committed)
- Git repo on GitHub required (Vercel imports from there)

### B — Streamlit Cloud
- `streamlit_app.py` is a standalone Python app replicating all features
- Deployed from the same GitHub repo via share.streamlit.io
- API key stored in Streamlit Cloud Secrets (TOML format)

### C — VPS / nginx (manual)
- Vite build output (`dist/`) served as static files by nginx
- FastAPI or Flask backend proxied through nginx
- API key stored in a `.env` file on the server, loaded by systemd/supervisor
- See deployment notes below for nginx config sketch

## OpenWeatherMap Setup (required before any deployment)

1. Register at https://openweathermap.org/appid (free, no credit card)
2. After login → "API keys" tab → copy the default key (or generate a named one)
3. The free "Current Weather Data" endpoint is all this app uses
4. New keys activate within a few minutes, sometimes up to 2 hours

### Where to put the key

| Platform         | Where                                      |
|------------------|--------------------------------------------|
| Local dev        | `.env` file → `OPENWEATHER_API_KEY=xxx`    |
| Vercel           | Project → Settings → Environment Variables |
| Streamlit Cloud  | App → Settings → Secrets (TOML)            |
| VPS              | `/etc/app.env` sourced by systemd unit     |

## Git / GitHub Workflow

Both Vercel and Streamlit Cloud deploy directly from a GitHub repository.

Steps:
1. `git init && git add . && git commit -m "initial"`
2. Create a new repo on github.com (no README, no .gitignore — keep it empty)
3. `git remote add origin https://github.com/<you>/<repo>.git`
4. `git push -u origin main`
5. Connect the repo in Vercel (vercel.com → Import Project) or Streamlit Cloud

Subsequent deploys happen automatically on every push to `main`.

## VPS / nginx Deployment Notes (sketch)

```nginx
# /etc/nginx/sites-available/demo
server {
    listen 80;
    server_name your.domain.com;

    # Serve React build
    root /var/www/demo/dist;
    index index.html;
    location / {
        try_files $uri $uri/ /index.html;
    }

    # Proxy Python backend
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
    }
}
```

Run the backend with:
```bash
uvicorn api.server:app --host 127.0.0.1 --port 8000
```

## File Map

```
vercel_test/
├── business_requirements.md   ← this file
├── .gitignore
├── vercel.json                ← Vercel build config
├── package.json               ← Node deps (React, Vite)
├── index.html                 ← Vite entry point
├── vite.config.js
├── src/
│   ├── main.jsx
│   ├── App.jsx
│   ├── App.css
│   └── components/
│       ├── DiceRoller.jsx
│       └── WeatherWidget.jsx
├── api/
│   ├── weather.py             ← Vercel serverless function
│   └── server.py              ← FastAPI server for VPS
├── requirements.txt           ← Python deps (Vercel + Streamlit + VPS)
├── streamlit_app.py           ← Standalone Streamlit version
└── .env.example               ← Template — copy to .env, fill in key
```
