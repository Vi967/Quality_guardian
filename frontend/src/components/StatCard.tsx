import '../styles/StatCard.css'

interface StatCardProps {
  title: string
  value: string | number
  icon: string
  color: 'blue' | 'green' | 'red' | 'orange' | 'purple'
  trend?: {
    value: number
    isPositive: boolean
  }
  subtitle?: string
}

const StatCard = ({ title, value, icon, color, trend, subtitle }: StatCardProps) => {
  return (
    <div className={`stat-card ${color}`}>
      <div className="stat-icon">
        <i className={icon}></i>
      </div>
      <div className="stat-content">
        <h3>{title}</h3>
        <div className="stat-value">{value}</div>
        {subtitle && <p className="stat-subtitle">{subtitle}</p>}
        {trend && (
          <div className={`stat-trend ${trend.isPositive ? 'positive' : 'negative'}`}>
            <i className={`fas fa-${trend.isPositive ? 'arrow-up' : 'arrow-down'}`}></i>
            <span>{trend.value}%</span>
          </div>
        )}
      </div>
    </div>
  )
}

export default StatCard