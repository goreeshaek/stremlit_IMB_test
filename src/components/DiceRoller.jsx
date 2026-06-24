import { useState, useCallback } from 'react'

const SIZE = 88
const HALF = SIZE / 2

// Cube rotation to bring each face number toward the viewer
const FACE_TRANSFORMS = {
  1: 'rotateX(0deg) rotateY(0deg)',
  2: 'rotateY(-90deg)',
  3: 'rotateX(-90deg)',
  4: 'rotateX(90deg)',
  5: 'rotateY(90deg)',
  6: 'rotateY(180deg)',
}

// [gridRow, gridColumn] in a 3×3 grid (1-indexed)
const PIP_POSITIONS = {
  1: [[2, 2]],
  2: [[1, 3], [3, 1]],
  3: [[1, 3], [2, 2], [3, 1]],
  4: [[1, 1], [1, 3], [3, 1], [3, 3]],
  5: [[1, 1], [1, 3], [2, 2], [3, 1], [3, 3]],
  6: [[1, 1], [1, 3], [2, 1], [2, 3], [3, 1], [3, 3]],
}

function CubeFace({ faceNumber }) {
  return (
    <div className={`cube-face cube-face-${faceNumber}`}>
      <div className="cube-face-inner">
        {PIP_POSITIONS[faceNumber].map(([row, col], i) => (
          <span key={i} className="pip" style={{ gridRow: row, gridColumn: col }} />
        ))}
      </div>
    </div>
  )
}

function Die({ value, rolling }) {
  return (
    <div className="die-scene">
      <div
        className={`die-cube${rolling ? ' die-rolling' : ''}`}
        style={rolling ? undefined : { transform: FACE_TRANSFORMS[value] }}
      >
        {[1, 2, 3, 4, 5, 6].map(n => <CubeFace key={n} faceNumber={n} />)}
      </div>
    </div>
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
      setDice([Math.ceil(Math.random() * 6), Math.ceil(Math.random() * 6)])
      setRolling(false)
      setHasRolled(true)
    }, 1600)
  }, [rolling])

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
          <span className="die-sum">Sum: <strong>{dice[0] + dice[1]}</strong></span>
        </div>
      )}
      <button onClick={roll} disabled={rolling} className="btn">
        {rolling ? 'Rolling…' : hasRolled ? 'Roll Again' : 'Roll Dice'}
      </button>
    </section>
  )
}
