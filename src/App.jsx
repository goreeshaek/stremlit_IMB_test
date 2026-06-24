import DiceRoller from './components/DiceRoller'
import WeatherWidget from './components/WeatherWidget'

export default function App() {
  return (
    <div className="app">
      <h1>Deploy Demo</h1>
      <p className="subtitle">Dice roller &amp; live weather — running on React + Python</p>
      <div className="panels">
        <DiceRoller />
        <WeatherWidget />
      </div>
    </div>
  )
}
