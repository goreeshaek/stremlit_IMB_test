import { useState, useCallback } from 'react'

const PIPS = {
  1: [[50, 50]],
  2: [[25, 28], [75, 72]],
  3: [[25, 25], [50, 50], [75, 75]],
  4: [[25, 25], [75, 25], [25, 75], [75, 75]],
  5: [[25, 25], [75, 25], [50, 50], [25, 75], [75, 75]],
  6: [[25, 22], [75, 22], [25, 50], [75, 50], [25, 78], [75, 78]],
}

function Die({ value, rolling }) {
  return (
    <svg
      viewBox="0 0 100 100"
      className={`die ${rolling ? 'rolling' : ''}`}
      xmlns="http://www.w3.org/2000/svg"
    >
      <rect x="5" y="5" width="90" height="90" rx="18" ry="18" className="die-face" />
      {PIPS[value].map(([cx, cy], i) => (
        <circle key={i} cx={cx} cy={cy} r="7.5" className="die-pip" />
      ))}
    </svg>
  )
}

export default function DiceRoller() {
  const [dice, setDice] = useState([1, 1])
  const [rolling, setRolling] = useState(false)
  const [hasRolled, setHasRolled] = useState(false)

  const roll = useCallback(() => {
    if (rolling) return
    setRolling(true)
    setTimeout(() => {
      const d1 = Math.ceil(Math.random() * 6)
      const d2 = Math.ceil(Math.random() * 6)
      setDice([d1, d2])
      setRolling(false)
      setHasRolled(true)
    }, 1500)
  }, [rolling])

  const sum = dice[0] + dice[1]

  return (
    <section className="panel">
      <h2>Dice Roller</h2>
      <div className="dice-area">
        <Die value={dice[0]} rolling={rolling} />
        <Die value={dice[1]} rolling={rolling} />
      </div>
      {hasRolled && !rolling && (
        <div className="dice-result">
          <span className="die-label">Die 1: <strong>{dice[0]}</strong></span>
          <span className="die-label">Die 2: <strong>{dice[1]}</strong></span>
          <span className="die-sum">Sum: <strong>{sum}</strong></span>
        </div>
      )}
      <button onClick={roll} disabled={rolling} className="btn">
        {rolling ? 'Rolling…' : hasRolled ? 'Roll Again' : 'Roll Dice'}
      </button>
    </section>
  )
}
