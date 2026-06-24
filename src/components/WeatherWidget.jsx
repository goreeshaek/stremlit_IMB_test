import { useState, useCallback } from 'react'

export default function WeatherWidget() {
  const [city, setCity] = useState('')
  const [weather, setWeather] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const fetchWeather = useCallback(async () => {
    const trimmed = city.trim()
    if (!trimmed) return
    setLoading(true)
    setError(null)
    setWeather(null)
    try {
      const res = await fetch(`/api/weather?city=${encodeURIComponent(trimmed)}`)
      const data = await res.json()
      if (!res.ok) {
        setError(data.error || 'Could not fetch weather.')
      } else {
        setWeather(data)
      }
    } catch {
      setError('Network error — is the backend running?')
    } finally {
      setLoading(false)
    }
  }, [city])

  const onKeyDown = useCallback(
    (e) => { if (e.key === 'Enter') fetchWeather() },
    [fetchWeather],
  )

  const toF = (c) => ((c * 9) / 5 + 32).toFixed(1)

  return (
    <section className="panel">
      <h2>City Weather</h2>
      <div className="weather-input-row">
        <input
          type="text"
          placeholder="City name…"
          value={city}
          onChange={(e) => setCity(e.target.value)}
          onKeyDown={onKeyDown}
          className="city-input"
        />
        <button onClick={fetchWeather} disabled={loading || !city.trim()} className="btn">
          {loading ? 'Loading…' : 'Get Temperature'}
        </button>
      </div>

      {error && <p className="weather-error">{error}</p>}

      {weather && (
        <div className="weather-result">
          <p className="weather-city">{weather.city}, {weather.country}</p>
          <p className="weather-temp">
            <span className="temp-c">{weather.temp_c.toFixed(1)} °C</span>
            <span className="temp-sep">/</span>
            <span className="temp-f">{toF(weather.temp_c)} °F</span>
          </p>
          <p className="weather-desc">{weather.description}</p>
          <p className="weather-meta">
            Humidity {weather.humidity}% · Feels like {weather.feels_like_c.toFixed(1)} °C
          </p>
        </div>
      )}
    </section>
  )
}
