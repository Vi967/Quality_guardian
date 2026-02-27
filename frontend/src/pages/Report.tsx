import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import DownloadButtons from '../components/DownloadButtons';
import '../styles/Report.css';

interface Issue {
  id: number;
  row: number;
  field: string;
  issue_type: 'missing' | 'invalid' | 'duplicate' | 'format';
  description: string;
  suggested_fix: string;
  confidence: number;
}

interface QualityAnalysis {
  total_issues: number;
  issues_by_type: Record<string, number>;
  quality_score: number;
  column_stats: Record<string, any>;
  summary: any;
  detailed_issues?: any[];
}

interface DatasetInfo {
  filename: string;
  uploaded_at: string;
  records: number;
  columns: string[];
  file_path?: string;
}

const Report: React.FC = () => {
  const { datasetId } = useParams<{ datasetId: string }>();
  const navigate = useNavigate();
  const [dataset, setDataset] = useState<DatasetInfo | null>(null);
  const [analysis, setAnalysis] = useState<QualityAnalysis | null>(null);
  const [issues, setIssues] = useState<Issue[]>([]);
  const [previewData, setPreviewData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (datasetId) {
      fetchReportData();
    }
  }, [datasetId]);

  const fetchReportData = async () => {
    try {
      setLoading(true);
      setError(null);
      
      // Fetch report from backend
      const response = await fetch(`http://localhost:8000/api/report/${datasetId}`);
      
      if (!response.ok) {
        throw new Error(`Failed to fetch report: ${response.statusText}`);
      }
      
      const report = await response.json();
      
      // Extract dataset info
      if (report.dataset_info) {
        setDataset(report.dataset_info);
      }
      
      // Extract analysis
      if (report.quality_analysis) {
        const analysisData = report.quality_analysis;
        setAnalysis(analysisData);
        
        // Convert issues from analysis to our format
        const issuesList: Issue[] = [];
        if (analysisData.detailed_issues && Array.isArray(analysisData.detailed_issues)) {
          analysisData.detailed_issues.forEach((issue: any, index: number) => {
            issuesList.push({
              id: index + 1,
              row: issue.row || 0,
              field: issue.column || 'Unknown',
              issue_type: mapIssueType(issue.issue_type || ''),
              description: issue.description || 'No description',
              suggested_fix: issue.suggested_fix || 'No fix suggested',
              confidence: issue.confidence || 0
            });
          });
        }
        setIssues(issuesList);
      }
      
      // Try to fetch cleaned data for preview
      try {
        const cleanedResponse = await fetch(`http://localhost:8000/api/download/${datasetId}/json?data_type=cleaned`);
        if (cleanedResponse.ok) {
          const cleanedData = await cleanedResponse.json();
          setPreviewData(cleanedData.slice(0, 10)); // First 10 rows for preview
        }
      } catch (previewError) {
        console.log('Preview data not available');
      }
      
    } catch (error: any) {
      setError(error.message || 'Failed to load report');
    } finally {
      setLoading(false);
    }
  };

  const mapIssueType = (type: string): Issue['issue_type'] => {
    const typeLower = type.toLowerCase();
    if (typeLower.includes('missing')) return 'missing';
    if (typeLower.includes('invalid')) return 'invalid';
    if (typeLower.includes('duplicate')) return 'duplicate';
    if (typeLower.includes('format')) return 'format';
    return 'invalid';
  };

  const handleDownloadCSV = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/download/${datasetId}/csv?data_type=cleaned`);
      if (!response.ok) throw new Error('Download failed');
      
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${dataset?.filename?.replace('.csv', '') || 'cleaned_data'}_cleaned.csv`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      alert('Failed to download CSV');
    }
  };

  const handleDownloadJSON = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/download/${datasetId}/json?data_type=cleaned`);
      if (!response.ok) throw new Error('Download failed');
      
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${dataset?.filename?.replace('.csv', '') || 'cleaned_data'}_cleaned.json`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      alert('Failed to download JSON');
    }
  };

  const handleDownloadNormalizedCSV = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/download/${datasetId}/csv?data_type=normalized`);
      if (!response.ok) throw new Error('Download failed');
      
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${dataset?.filename?.replace('.csv', '') || 'normalized_data'}_normalized.csv`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      alert('Failed to download normalized CSV');
    }
  };

  const handleGenerateReport = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/report/${datasetId}`);
      if (!response.ok) throw new Error('Report generation failed');
      
      const data = await response.json();
      
      // Create downloadable JSON report
      const reportBlob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = window.URL.createObjectURL(reportBlob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${dataset?.filename?.replace('.csv', '') || 'quality_report'}_report.json`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
      
    } catch (error) {
      alert('Failed to generate report');
    }
  };

  if (loading) {
    return (
      <div className="container">
        <div className="loading-state">
          <div className="spinner"></div>
          <p>Generating quality report...</p>
        </div>
      </div>
    );
  }

  if (error || !dataset || !analysis) {
    return (
      <div className="container">
        <div className="error-state">
          <i className="fas fa-exclamation-triangle"></i>
          <h2>Report Not Found</h2>
          <p>{error || 'Unable to load the quality report'}</p>
          <button className="btn-primary" onClick={() => navigate('/')}>
            Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  const totalIssues = analysis.total_issues || 0;
  const qualityScore = analysis.quality_score || 0;

  return (
    <div className="container">
      <div className="report-header">
        <div>
          <h1>Quality Report: {dataset.filename}</h1>
          <p className="report-id">Dataset ID: {datasetId}</p>
          <div className="report-meta">
            <span><i className="fas fa-calendar"></i> Uploaded: {new Date(dataset.uploaded_at).toLocaleDateString()}</span>
            <span><i className="fas fa-database"></i> Records: {dataset.records?.toLocaleString() || 'N/A'}</span>
            <span><i className="fas fa-list"></i> Columns: {dataset.columns?.length || 0}</span>
          </div>
        </div>
        <div className="report-score">
          <div className="quality-meter">
            <div className="meter-circle">
              <span className="score">{qualityScore}%</span>
            </div>
          </div>
        </div>
      </div>

      <div className="report-stats">
        <div className="stat-card">
          <div className="stat-icon red">
            <i className="fas fa-exclamation-triangle"></i>
          </div>
          <div className="stat-content">
            <h3>Total Issues</h3>
            <p className="stat-value">{totalIssues}</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon green">
            <i className="fas fa-chart-line"></i>
          </div>
          <div className="stat-content">
            <h3>Quality Score</h3>
            <p className="stat-value">{qualityScore}%</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon blue">
            <i className="fas fa-database"></i>
          </div>
          <div className="stat-content">
            <h3>Records</h3>
            <p className="stat-value">{dataset.records?.toLocaleString() || '0'}</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon purple">
            <i className="fas fa-list"></i>
          </div>
          <div className="stat-content">
            <h3>Columns</h3>
            <p className="stat-value">{dataset.columns?.length || 0}</p>
          </div>
        </div>
      </div>

      {analysis.issues_by_type && Object.keys(analysis.issues_by_type).length > 0 && (
        <div className="issues-breakdown card">
          <h2>Issues Breakdown</h2>
          <div className="breakdown-grid">
            {Object.entries(analysis.issues_by_type).map(([type, count]) => (
              <div key={type} className="breakdown-item">
                <span className="breakdown-type">{type}</span>
                <span className="breakdown-count">{count}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {issues.length > 0 && (
        <div className="issues-table card">
          <h2>Detailed Issues</h2>
          <table>
            <thead>
              <tr>
                <th>ID</th>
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
                  <td>{issue.id}</td>
                  <td>{issue.row}</td>
                  <td>{issue.field}</td>
                  <td><span className={`issue-badge ${issue.issue_type}`}>{issue.issue_type}</span></td>
                  <td>{issue.description}</td>
                  <td>{issue.suggested_fix}</td>
                  <td>{issue.confidence}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {analysis.column_stats && Object.keys(analysis.column_stats).length > 0 && (
        <div className="column-stats card">
          <h2>Column Statistics</h2>
          <div className="stats-table">
            <table>
              <thead>
                <tr>
                  <th>Column</th>
                  <th>Missing Values</th>
                  <th>Unique Values</th>
                  <th>Data Type</th>
                  <th>Completeness</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(analysis.column_stats).map(([column, stats]: [string, any]) => {
                  const totalRecords = dataset.records || 1;
                  const missingCount = stats.missing_values || 0;
                  const completeness = 100 - (missingCount / totalRecords * 100);
                  
                  return (
                    <tr key={column}>
                      <td>{column}</td>
                      <td>{missingCount}</td>
                      <td>{stats.unique_values || 0}</td>
                      <td>{stats.data_type || 'Unknown'}</td>
                      <td>
                        <div className="completeness-bar">
                          <div 
                            className="completeness-fill"
                            style={{ width: `${Math.min(completeness, 100)}%` }}
                          ></div>
                          <span className="completeness-text">{completeness.toFixed(1)}%</span>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}

      <DownloadButtons
        onDownloadCSV={handleDownloadCSV}
        onDownloadJSON={handleDownloadJSON}
        onDownloadNormalizedCSV={handleDownloadNormalizedCSV}
        onGenerateReport={handleGenerateReport}
        isLoading={loading}
      />
    </div>
  );
};

export default Report;