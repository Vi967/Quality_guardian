import React from 'react';
import '../styles/DownloadButtons.css';

interface DownloadButtonsProps {
  onDownloadCSV: () => void;
  onDownloadJSON: () => void;
  onDownloadNormalizedCSV?: () => void;
  onDownloadNormalizedJSON?: () => void;
  onGenerateReport: () => void;
  isLoading?: boolean;
}

const DownloadButtons: React.FC<DownloadButtonsProps> = ({ 
  onDownloadCSV, 
  onDownloadJSON, 
  onDownloadNormalizedCSV,
  onDownloadNormalizedJSON,
  onGenerateReport,
  isLoading = false 
}) => {
  return (
    <div className="download-buttons card">
      <h3>Export Data</h3>
      <div className="buttons-grid">
        <button 
          className="download-btn csv"
          onClick={onDownloadCSV}
          disabled={isLoading}
        >
          <div className="btn-icon">
            <i className="fas fa-file-csv"></i>
          </div>
          <div className="btn-content">
            <span className="btn-title">Download CSV</span>
            <span className="btn-subtitle">Comma-separated values format</span>
          </div>
          <i className="fas fa-download btn-arrow"></i>
        </button>
        
        <button 
          className="download-btn json"
          onClick={onDownloadJSON}
          disabled={isLoading}
        >
          <div className="btn-icon">
            <i className="fas fa-file-code"></i>
          </div>
          <div className="btn-content">
            <span className="btn-title">Download JSON</span>
            <span className="btn-subtitle">Structured data format</span>
          </div>
          <i className="fas fa-download btn-arrow"></i>
        </button>
        
        {onDownloadNormalizedCSV && (
          <button 
            className="download-btn normalized"
            onClick={onDownloadNormalizedCSV}
            disabled={isLoading}
          >
            <div className="btn-icon">
              <i className="fas fa-chart-line"></i>
            </div>
            <div className="btn-content">
              <span className="btn-title">Normalized CSV</span>
              <span className="btn-subtitle">Z-score normalized data</span>
            </div>
            <i className="fas fa-download btn-arrow"></i>
          </button>
        )}
         {onDownloadNormalizedJSON && (
          <button 
            className="download-btn normalized"
            onClick={onDownloadNormalizedJSON}
            disabled={isLoading}
          >
            <div className="btn-icon">
              <i className="fas fa-chart-line"></i>
            </div>
            <div className="btn-content">
              <span className="btn-title">Download Normalized JSON</span>
              <span className="btn-subtitle">Z-score normalized + cleaned</span>
            </div>
            <i className="fas fa-download btn-arrow"></i>
          </button>
        )}
        
        <button 
          className="download-btn report"
          onClick={onGenerateReport}
          disabled={isLoading}
        >
          <div className="btn-icon">
            <i className="fas fa-chart-bar"></i>
          </div>
          <div className="btn-content">
            <span className="btn-title">Generate Report</span>
            <span className="btn-subtitle">Quality analysis JSON</span>
          </div>
          <i className="fas fa-arrow-right btn-arrow"></i>
        </button>
      </div>
    </div>
  );
};

export default DownloadButtons;