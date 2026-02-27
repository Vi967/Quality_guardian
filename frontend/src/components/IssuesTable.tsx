import '../styles/IssuesTable.css'

interface Issue {
  id: number
  row: number
  field: string
  issue_type: 'missing' | 'invalid' | 'duplicate' | 'format'
  description: string
  suggested_fix: string
  confidence: number
}

interface IssuesTableProps {
  issues: Issue[]
}

const IssuesTable = ({ issues }: IssuesTableProps) => {
  const getIssueTypeColor = (type: string) => {
    switch(type) {
      case 'missing': return '#f59e0b'
      case 'invalid': return '#ef4444'
      case 'duplicate': return '#8b5cf6'
      case 'format': return '#3b82f6'
      default: return '#64748b'
    }
  }

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 90) return '#10b981'
    if (confidence >= 70) return '#f59e0b'
    return '#ef4444'
  }

  return (
    <div className="issues-table card">
      <div className="table-header">
        <h2>Data Quality Issues</h2>
        <div className="table-stats">
          <div className="stat-item">
            <span className="stat-label">Total Issues</span>
            <span className="stat-value">{issues.length}</span>
          </div>
        </div>
      </div>

      {issues.length > 0 ? (
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Row</th>
                <th>Field</th>
                <th>Issue Type</th>
                <th>Description</th>
                <th>Suggested Fix</th>
                <th>Confidence</th>
              </tr>
            </thead>
            <tbody>
              {issues.map(issue => (
                <tr key={issue.id}>
                  <td className="row-number">#{issue.row + 1}</td>
                  <td>
                    <span className="field-tag">{issue.field}</span>
                  </td>
                  <td>
                    <span 
                      className="issue-type"
                      style={{ backgroundColor: getIssueTypeColor(issue.issue_type) }}
                    >
                      {issue.issue_type}
                    </span>
                  </td>
                  <td>{issue.description}</td>
                  <td>{issue.suggested_fix || 'N/A'}</td>
                  <td>
                    <div className="confidence-cell">
                      <div 
                        className="confidence-bar"
                        style={{
                          width: `${issue.confidence}%`,
                          backgroundColor: getConfidenceColor(issue.confidence)
                        }}
                      />
                      <span>{issue.confidence}%</span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="empty-state">
          <i className="fas fa-check-circle"></i>
          <h3>No Issues Found</h3>
          <p>Your dataset has excellent quality!</p>
        </div>
      )}
    </div>
  )
}

export default IssuesTable