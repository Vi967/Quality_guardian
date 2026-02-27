import '../styles/LoadingScreen.css'

const LoadingScreen = () => {
  return (
    <div className="loading-screen">
      <div className="loading-content">
        <div className="loading-logo">
          <i className="fas fa-shield-check"></i>
        </div>
        <h2>AI Data Quality Guardian</h2>
        <p>Initializing quality analysis engine...</p>
        <div className="loading-progress">
          <div className="progress-bar">
            <div className="progress-fill"></div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default LoadingScreen