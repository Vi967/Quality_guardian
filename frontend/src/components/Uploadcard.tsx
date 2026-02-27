import { useState, useRef } from 'react'
import '../styles/UploadCard.css'

interface UploadCardProps {
  onUploadComplete: (file: File) => void
  isUploading?: boolean
}

const UploadCard = ({ onUploadComplete, isUploading = false }: UploadCardProps) => {
  const [isDragging, setIsDragging] = useState(false)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [validation, setValidation] = useState<{
    isValid: boolean
    message: string
  } | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(true)
  }

  const handleDragLeave = () => {
    setIsDragging(false)
  }

  const validateFile = (file: File) => {
    // File type validation
    if (!file.name.endsWith('.csv')) {
      return { isValid: false, message: 'Only CSV files are supported' }
    }

    // File size validation (50MB limit)
    if (file.size > 50 * 1024 * 1024) {
      return { isValid: false, message: 'File size must be less than 50MB' }
    }

    return { isValid: true, message: 'File validated successfully' }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)
    
    const files = Array.from(e.dataTransfer.files)
    const file = files[0]
    
    if (file) {
      const validationResult = validateFile(file)
      setValidation(validationResult)
      
      if (validationResult.isValid) {
        setSelectedFile(file)
      } else {
        alert(validationResult.message)
      }
    }
  }

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      const validationResult = validateFile(file)
      setValidation(validationResult)
      
      if (validationResult.isValid) {
        setSelectedFile(file)
      } else {
        alert(validationResult.message)
      }
    }
  }

  const handleUpload = () => {
    if (selectedFile) {
      onUploadComplete(selectedFile)
    }
  }

  const handleBrowseClick = () => {
    fileInputRef.current?.click()
  }

  return (
    <div className="upload-card">
      <div className="upload-header">
        <div className="upload-title">
          <i className="fas fa-cloud-upload-alt"></i>
          <div>
            <h2>Upload Dataset</h2>
            <p>Upload CSV files for AI-powered quality analysis</p>
          </div>
        </div>
        <div className="upload-steps">
          <div className="step active">
            <div className="step-number">1</div>
            <span>Upload</span>
          </div>
          <div className="step-divider"></div>
          <div className="step">
            <div className="step-number">2</div>
            <span>Analyze</span>
          </div>
          <div className="step-divider"></div>
          <div className="step">
            <div className="step-number">3</div>
            <span>Results</span>
          </div>
        </div>
      </div>
      
      {selectedFile ? (
        <div className="file-selected-panel">
          <div className="file-preview">
            <div className="file-icon">
              <i className="fas fa-file-csv"></i>
            </div>
            <div className="file-details">
              <h3>{selectedFile.name}</h3>
              <div className="file-meta">
                <span><i className="fas fa-hdd"></i> {(selectedFile.size / 1024).toFixed(2)} KB</span>
                <span><i className="fas fa-calendar"></i> Uploaded just now</span>
              </div>
              {validation && (
                <div className={`validation-status ${validation.isValid ? 'valid' : 'invalid'}`}>
                  <i className={`fas fa-${validation.isValid ? 'check-circle' : 'exclamation-circle'}`}></i>
                  {validation.message}
                </div>
              )}
            </div>
          </div>
          
          <div className="upload-actions">
            <button 
              className="btn-secondary"
              onClick={() => setSelectedFile(null)}
              disabled={isUploading}
            >
              <i className="fas fa-times"></i>
              Cancel
            </button>
            <button 
              className="btn-primary"
              onClick={handleUpload}
              disabled={isUploading}
            >
              {isUploading ? (
                <>
                  <i className="fas fa-spinner fa-spin"></i>
                  Processing...
                </>
              ) : (
                <>
                  <i className="fas fa-play"></i>
                  Start Analysis
                </>
              )}
            </button>
          </div>
        </div>
      ) : (
        <div 
          className={`upload-dropzone ${isDragging ? 'dragging' : ''}`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={handleBrowseClick}
        >
          <div className="dropzone-content">
            <div className="dropzone-icon">
              <i className="fas fa-cloud-upload-alt"></i>
            </div>
            <div className="dropzone-text">
              <h3>Drag & drop your CSV file</h3>
              <p>or click to browse files</p>
            </div>
            <input 
              ref={fileInputRef}
              type="file" 
              accept=".csv" 
              onChange={handleFileSelect}
              style={{ display: 'none' }}
            />
          </div>
          <div className="dropzone-footer">
            <p><i className="fas fa-info-circle"></i> Maximum file size: 50MB</p>
          </div>
        </div>
      )}
      
      <div className="upload-guidance">
        <h4><i className="fas fa-lightbulb"></i> Upload Guidelines</h4>
        <div className="guidance-grid">
          <div className="guidance-item">
            <div className="guidance-icon">
              <i className="fas fa-file-alt"></i>
            </div>
            <div>
              <h5>Required Format</h5>
              <p>CSV files with headers in first row</p>
            </div>
          </div>
          <div className="guidance-item">
            <div className="guidance-icon">
              <i className="fas fa-columns"></i>
            </div>
            <div>
              <h5>Expected Columns</h5>
              <p>company_name, email, phone, industry, etc.</p>
            </div>
          </div>
          <div className="guidance-item">
            <div className="guidance-icon">
              <i className="fas fa-database"></i>
            </div>
            <div>
              <h5>Data Types</h5>
              <p>Supports strings, numbers, emails, URLs</p>
            </div>
          </div>
          <div className="guidance-item">
            <div className="guidance-icon">
              <i className="fas fa-shield-alt"></i>
            </div>
            <div>
              <h5>Security</h5>
              <p>Your data is processed securely</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default UploadCard