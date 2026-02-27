import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:3000/api'

export interface Dataset {
  id: string
  filename: string
  records: number
  uploadedAt: string
  qualityScore: number
  status: 'processing' | 'completed' | 'failed'
}

export interface Issue {
  id: number
  row: number
  field: string
  issueType: 'missing' | 'invalid' | 'duplicate' | 'format'
  description: string
  suggestedFix: string
  confidence: number
  status: 'pending' | 'fixed' | 'ignored'
}

export interface QualityMetrics {
  completeness: number
  accuracy: number
  consistency: number
  uniqueness: number
  overallScore: number
}

export const api = {
  // Upload dataset
  async uploadDataset(file: File) {
    const formData = new FormData()
    formData.append('file', file)
    
    const response = await axios.post(`${API_BASE_URL}/upload`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    
    return response.data
  },

  // Get dataset analysis
  async getDatasetAnalysis(id: string) {
    const response = await axios.get(`${API_BASE_URL}/datasets/${id}/analysis`)
    return response.data
  },

  // Get issues
  async getIssues(datasetId: string) {
    const response = await axios.get(`${API_BASE_URL}/datasets/${datasetId}/issues`)
    return response.data
  },

  // Fix issue
  async fixIssue(datasetId: string, issueId: number, fix: string) {
    const response = await axios.post(`${API_BASE_URL}/datasets/${datasetId}/issues/${issueId}/fix`, { fix })
    return response.data
  },

  // Ignore issue
  async ignoreIssue(datasetId: string, issueId: number) {
    const response = await axios.post(`${API_BASE_URL}/datasets/${datasetId}/issues/${issueId}/ignore`)
    return response.data
  },

  // Download cleaned data
  async downloadCleanedData(datasetId: string, format: 'csv' | 'json') {
    const response = await axios.get(`${API_BASE_URL}/datasets/${datasetId}/download/${format}`, {
      responseType: 'blob'
    })
    return response.data
  },

  // Generate report
  async generateReport(datasetId: string) {
    const response = await axios.get(`${API_BASE_URL}/datasets/${datasetId}/report`, {
      responseType: 'blob'
    })
    return response.data
  },

  // Get quality metrics
  async getQualityMetrics(datasetId: string): Promise<QualityMetrics> {
    const response = await axios.get(`${API_BASE_URL}/datasets/${datasetId}/metrics`)
    return response.data
  },

  // Get recent datasets
  async getRecentDatasets(limit: number = 5) {
    const response = await axios.get(`${API_BASE_URL}/datasets/recent?limit=${limit}`)
    return response.data
  }
}