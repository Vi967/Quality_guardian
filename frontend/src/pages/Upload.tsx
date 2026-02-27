import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

const Upload = () => {
  const [file, setFile] = useState<File | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string>('');
  const navigate = useNavigate();

  const allowedExtensions = [
    '.csv', '.xlsx', '.xls', '.xlsm', '.json',
    '.txt', '.tsv'
  ];

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    
    if (!selectedFile) {
      setFile(null);
      return;
    }

    const fileExt = selectedFile.name.toLowerCase().slice(selectedFile.name.lastIndexOf('.'));
    
    if (!allowedExtensions.includes(fileExt)) {
      setError(`Unsupported file format. Allowed: ${allowedExtensions.join(', ')}`);
      setFile(null);
      e.target.value = '';
      return;
    }

    setFile(selectedFile);
    setError('');
  };

  const handleUpload = async () => {
    console.log('=== UPLOAD START ===');
    
    if (!file) {
      setError('Please select a file first');
      return;
    }

    setIsLoading(true);
    setError('');

    const formData = new FormData();
    formData.append('file', file);
    
    const API_URL = 'http://localhost:8000/upload';
    console.log('Calling API:', API_URL);

    try {
      // First test connection
      try {
        const testResponse = await fetch('http://localhost:8000/health');
        console.log('Health check:', testResponse.status);
        if (!testResponse.ok) {
          throw new Error(`Backend returned ${testResponse.status}`);
        }
      } catch (testError: any) {
        throw new Error(`Cannot connect to backend: ${testError.message}`);
      }
      
      // Upload file
      console.log('Uploading file...');
      const response = await fetch(API_URL, {
        method: 'POST',
        body: formData,
      });

      console.log('Upload response:', response.status);
      
      if (!response.ok) {
        let errorMessage = `HTTP ${response.status}`;
        
        try {
          const errorData = await response.json();
          errorMessage = errorData.detail || errorMessage;
        } catch {
          const errorText = await response.text();
          errorMessage = errorText || errorMessage;
        }
        
        throw new Error(errorMessage);
      }

      const result = await response.json();
      console.log('Upload successful:', result);
      
      // Process the dataset
      console.log('Processing dataset...');
      const processResponse = await fetch(`http://localhost:8000/process/${result.dataset_id}`);
      if (!processResponse.ok) {
        throw new Error('Failed to process dataset');
      }
      
      // Get the full report
      console.log('Getting report...');
      const reportResponse = await fetch(`http://localhost:8000/report/${result.dataset_id}`);
      if (!reportResponse.ok) {
        throw new Error('Failed to generate report');
      }
      
      const report = await reportResponse.json();
      
      // Navigate to report page
      navigate(`/report/${result.dataset_id}`, { state: { report } });
      
    } catch (error: any) {
      console.error('Upload error:', error);
      
      if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
        setError('Cannot connect to server. Make sure backend is running on http://localhost:8000');
      } else if (error.message.includes('404')) {
        setError('Endpoint not found. Make sure you are calling the correct URL.');
      } else if (error.message.includes('500')) {
        setError('Server error. Check backend logs.');
      } else {
        setError(`Upload failed: ${error.message}`);
      }
    } finally {
      console.log('=== UPLOAD END ===');
      setIsLoading(false);
    }
  };

  const getFileIcon = (fileName: string) => {
    const ext = fileName.toLowerCase().slice(fileName.lastIndexOf('.'));
    
    const icons: Record<string, string> = {
      '.csv': '📊',
      '.xlsx': '📈',
      '.xls': '📈',
      '.json': '📄',
      '.txt': '📝',
      '.tsv': '📋',
    };
    
    return icons[ext] || '📁';
  };

  const containerStyle = {
    maxWidth: '800px',
    margin: '0 auto',
    padding: '20px',
  };

  const cardStyle = {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '30px',
    boxShadow: '0 4px 20px rgba(0,0,0,0.1)',
  };

  const titleStyle = {
    fontSize: '28px',
    fontWeight: 'bold' as const,
    marginBottom: '10px',
    color: '#333',
    textAlign: 'center' as const,
  };

  const subtitleStyle = {
    fontSize: '16px',
    color: '#666',
    marginBottom: '30px',
    textAlign: 'center' as const,
  };

  const uploadBoxStyle = {
    border: '2px dashed #ddd',
    borderRadius: '10px',
    padding: '40px 20px',
    textAlign: 'center' as const,
    marginBottom: '20px',
    backgroundColor: '#fafafa',
    position: 'relative' as const,
  };

  const fileInputStyle = {
    display: 'none',
  };

  const browseButtonStyle = {
    display: 'inline-block',
    backgroundColor: '#007bff',
    color: 'white',
    padding: '10px 25px',
    borderRadius: '6px',
    cursor: 'pointer',
    fontSize: '14px',
    fontWeight: 'bold' as const,
    marginTop: '15px',
  };

  const errorStyle = {
    backgroundColor: '#f8d7da',
    color: '#721c24',
    padding: '12px',
    borderRadius: '6px',
    marginBottom: '20px',
    border: '1px solid #f5c6cb',
  };

  const uploadButtonStyle = {
    width: '100%',
    backgroundColor: '#28a745',
    color: 'white',
    border: 'none',
    padding: '15px',
    borderRadius: '8px',
    fontSize: '16px',
    fontWeight: 'bold' as const,
    cursor: 'pointer',
    marginBottom: '20px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    gap: '10px',
  };

  const buttonDisabledStyle = {
    backgroundColor: '#6c757d',
    cursor: 'not-allowed',
  };

  const spinnerStyle = {
    width: '20px',
    height: '20px',
    border: '3px solid rgba(255,255,255,0.3)',
    borderTop: '3px solid white',
    borderRadius: '50%',
    animation: 'spin 1s linear infinite',
  };

  return (
    <div style={containerStyle}>
      <div style={cardStyle}>
        <h2 style={titleStyle}>Upload Dataset</h2>
        <p style={subtitleStyle}>
          Upload your data files for AI-powered quality analysis
        </p>

        <div style={uploadBoxStyle}>
          <div style={{ fontSize: '48px', marginBottom: '15px' }}>📤</div>
          <p style={{ fontSize: '16px', color: '#666', marginBottom: '15px' }}>
            {file ? `Selected: ${file.name}` : 'Drag & drop or click to browse'}
          </p>
          {file && (
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '10px', marginTop: '10px' }}>
              <span style={{ fontSize: '20px' }}>{getFileIcon(file.name)}</span>
              <span style={{ fontWeight: 'bold', color: '#333' }}>{file.name}</span>
              <span style={{ color: '#666', fontSize: '14px' }}>
                ({(file.size / 1024 / 1024).toFixed(2)} MB)
              </span>
            </div>
          )}
          <input
            type="file"
            onChange={handleFileChange}
            accept={allowedExtensions.join(',')}
            style={fileInputStyle}
            id="file-upload"
          />
          <label htmlFor="file-upload" style={browseButtonStyle}>
            Browse Files
          </label>
        </div>

        {error && (
          <div style={errorStyle}>
            ⚠️ {error}
          </div>
        )}

        <button
          onClick={handleUpload}
          disabled={!file || isLoading}
          style={{
            ...uploadButtonStyle,
            ...(!file || isLoading ? buttonDisabledStyle : {})
          }}
        >
          {isLoading ? (
            <>
              <span style={spinnerStyle}></span>
              Uploading & Analyzing...
            </>
          ) : (
            'Upload & Analyze'
          )}
        </button>

        <div style={{ backgroundColor: '#e7f3ff', padding: '20px', borderRadius: '8px' }}>
          <h4>📋 What happens after upload?</h4>
          <ul style={{ margin: '10px 0 0 20px', padding: '0' }}>
            <li>✅ Automatic format detection</li>
            <li>✅ AI-powered quality analysis</li>
            <li>✅ Missing value detection with confidence scores</li>
            <li>✅ Data cleaning recommendations</li>
            <li>✅ Export cleaned data in multiple formats</li>
          </ul>
        </div>
      </div>
      
      <style>{`
        @keyframes spin {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
};

export default Upload;