import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import '../styles/Dashboard.css'

const Dashboard = () => {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)

  // No default data - show empty state
  const isEmpty = true

  if (loading) {
    return (
      <div className="container">
        <div className="loading-state">
          <div className="spinner"></div>
          <p>Loading dashboard...</p>
        </div>
      </div>
    )
  }

  if (isEmpty) {
    return (
      <div className="container">
        <div className="empty-dashboard">
          <div className="empty-icon">
            <i className="fas fa-chart-line"></i>
          </div>
          <h2>Welcome to AI Data Quality Guardian</h2>
          <p>Upload your first dataset to start analyzing data quality</p>
          <button className="btn-primary" onClick={() => navigate('/upload')}>
            <i className="fas fa-cloud-upload-alt"></i>
            Upload Your First Dataset
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="container">
      <div className="dashboard-header">
        <div>
          <h1>Data Quality Dashboard</h1>
          <p>Monitor and improve your B2B dataset quality</p>
        </div>
        <button className="btn-primary" onClick={() => navigate('/upload')}>
          <i className="fas fa-plus"></i>
          Upload New Dataset
        </button>
      </div>

      <div className="empty-state">
        <i className="fas fa-database"></i>
        <h3>No Datasets Yet</h3>
        <p>Upload a CSV file to see data quality metrics and analysis</p>
        <button className="btn-primary" onClick={() => navigate('/upload')}>
          Upload Dataset
        </button>
      </div>
    </div>
  )
}

export default Dashboard