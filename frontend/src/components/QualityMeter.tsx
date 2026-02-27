import '../styles/QualityMeter.css'

interface QualityMeterProps {
  score: number
  size?: 'small' | 'medium' | 'large'
  showLabel?: boolean
}

const QualityMeter = ({ score, size = 'medium', showLabel = true }: QualityMeterProps) => {
  const getColor = (score: number) => {
    if (score >= 90) return '#10b981'
    if (score >= 70) return '#f59e0b'
    return '#ef4444'
  }
  
  const getSize = () => {
    switch(size) {
      case 'small': return 80
      case 'large': return 180
      default: return 120
    }
  }
  
  const radius = getSize() / 2
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (score / 100) * circumference

  return (
    <div className="quality-meter">
      <div className={`meter-container ${size}`}>
        <svg width={getSize() * 1.2} height={getSize() * 1.2}>
          <circle
            className="meter-background"
            cx={getSize() * 0.6}
            cy={getSize() * 0.6}
            r={radius}
            strokeWidth="12"
          />
          <circle
            className="meter-progress"
            cx={getSize() * 0.6}
            cy={getSize() * 0.6}
            r={radius}
            strokeWidth="12"
            stroke={getColor(score)}
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            strokeLinecap="round"
            transform={`rotate(-90 ${getSize() * 0.6} ${getSize() * 0.6})`}
          />
        </svg>
        <div className="meter-score">
          <span className="score-number">{score.toFixed(0)}</span>
          {showLabel && <span className="score-label">Quality Score</span>}
        </div>
      </div>
      {showLabel && (
        <div className="meter-labels">
          <span className="label-poor">Poor</span>
          <span className="label-good">Good</span>
          <span className="label-excellent">Excellent</span>
        </div>
      )}
    </div>
  )
}

export default QualityMeter