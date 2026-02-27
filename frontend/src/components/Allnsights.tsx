import { useState } from 'react'
import '../styles/AIInsights.css'

interface Insight {
  id: number
  type: 'warning' | 'success' | 'info' | 'error'
  title: string
  description: string
  impact: 'high' | 'medium' | 'low'
  recommendation: string
  confidence: number
  metrics?: {
    label: string
    value: string
    change?: number
  }[]
}

interface AIInsightsProps {
  insights: Insight[]
  qualityScore: number
}

const AIInsights = ({ insights, qualityScore }: AIInsightsProps) => {
  const [activeTab, setActiveTab] = useState<'all' | 'high' | 'medium' | 'low'>('all')

  const filteredInsights = insights.filter(insight => 
    activeTab === 'all' || insight.impact === activeTab
  )

  const getImpactColor = (impact: string) => {
    switch(impact) {
      case 'high': return '#ef4444'
      case 'medium': return '#f59e0b'
      case 'low': return '#3b82f6'
      default: return '#64748b'
    }
  }

  const getTypeIcon = (type: string) => {
    switch(type) {
      case 'warning': return 'fa-exclamation-triangle'
      case 'success': return 'fa-check-circle'
      case 'info': return 'fa-info-circle'
      case 'error': return 'fa-times-circle'
      default: return 'fa-question-circle'
    }
  }

  const getTypeColor = (type: string) => {
    switch(type) {
      case 'warning': return '#f59e0b'
      case 'success': return '#10b981'
      case 'info': return '#3b82f6'
      case 'error': return '#ef4444'
      default: return '#64748b'
    }
  }

  return (
    <div className="ai-insights card">
      <div className="insights-header">
        <div className="header-left">
          <div className="ai-badge">
            <i className="fas fa-robot"></i>
            <span>AI Insights</span>
          </div>
          <h2>Intelligent Data Quality Analysis</h2>
          <p>Powered by machine learning to detect patterns and suggest improvements</p>
        </div>
        <div className="header-right">
          <div className="quality-score-display">
            <div className="score-value">{qualityScore}%</div>
            <div className="score-label">Overall Quality</div>
          </div>
        </div>
      </div>

      <div className="insights-tabs">
        <button 
          className={`insight-tab ${activeTab === 'all' ? 'active' : ''}`}
          onClick={() => setActiveTab('all')}
        >
          <span>All Insights</span>
          <span className="tab-count">{insights.length}</span>
        </button>
        <button 
          className={`insight-tab ${activeTab === 'high' ? 'active' : ''}`}
          onClick={() => setActiveTab('high')}
        >
          <span>High Impact</span>
          <span className="tab-count">{insights.filter(i => i.impact === 'high').length}</span>
        </button>
        <button 
          className={`insight-tab ${activeTab === 'medium' ? 'active' : ''}`}
          onClick={() => setActiveTab('medium')}
        >
          <span>Medium Impact</span>
          <span className="tab-count">{insights.filter(i => i.impact === 'medium').length}</span>
        </button>
        <button 
          className={`insight-tab ${activeTab === 'low' ? 'active' : ''}`}
          onClick={() => setActiveTab('low')}
        >
          <span>Low Impact</span>
          <span className="tab-count">{insights.filter(i => i.impact === 'low').length}</span>
        </button>
      </div>

      <div className="insights-grid">
        {filteredInsights.map(insight => (
          <div key={insight.id} className="insight-card">
            <div className="insight-header">
              <div className="insight-type" style={{ backgroundColor: getTypeColor(insight.type) }}>
                <i className={`fas ${getTypeIcon(insight.type)}`}></i>
              </div>
              <div className="insight-title">
                <h4>{insight.title}</h4>
                <span 
                  className="impact-badge"
                  style={{ backgroundColor: getImpactColor(insight.impact) }}
                >
                  {insight.impact.toUpperCase()} IMPACT
                </span>
              </div>
              <div className="insight-confidence">
                <div className="confidence-badge">{insight.confidence}%</div>
                <span>Confidence</span>
              </div>
            </div>
            
            <div className="insight-body">
              <p className="insight-description">{insight.description}</p>
              
              {insight.metrics && insight.metrics.length > 0 && (
                <div className="insight-metrics">
                  {insight.metrics.map((metric, index) => (
                    <div key={index} className="metric-item">
                      <span className="metric-label">{metric.label}</span>
                      <span className="metric-value">{metric.value}</span>
                      {metric.change && (
                        <span className={`metric-change ${metric.change >= 0 ? 'positive' : 'negative'}`}>
                          <i className={`fas fa-arrow-${metric.change >= 0 ? 'up' : 'down'}`}></i>
                          {Math.abs(metric.change)}%
                        </span>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
            
            <div className="insight-footer">
              <div className="recommendation">
                <strong><i className="fas fa-lightbulb"></i> Recommendation:</strong>
                <p>{insight.recommendation}</p>
              </div>
              <button className="btn-apply-recommendation">
                <i className="fas fa-magic"></i>
                Apply Fix
              </button>
            </div>
          </div>
        ))}
      </div>

      {filteredInsights.length === 0 && (
        <div className="no-insights">
          <i className="fas fa-check-circle"></i>
          <h3>No Insights Available</h3>
          <p>Upload a dataset to generate AI insights</p>
        </div>
      )}

      <div className="insights-footer">
        <div className="footer-note">
          <i className="fas fa-info-circle"></i>
          <p>AI insights are generated using machine learning models and may improve over time</p>
        </div>
        <div className="footer-actions">
          <button className="btn-secondary">
            <i className="fas fa-redo"></i>
            Refresh Insights
          </button>
          <button className="btn-primary">
            <i className="fas fa-download"></i>
            Export All Insights
          </button>
        </div>
      </div>
    </div>
  )
}

export default AIInsights