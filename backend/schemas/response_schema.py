from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime

class DatasetInfo(BaseModel):
    """Dataset information schema"""
    id: str
    filename: str
    records: int
    columns: List[str]
    uploaded_at: str
    file_path: str

class Issue(BaseModel):
    """Data quality issue schema"""
    row: int
    column: str
    issue_type: str
    description: str
    suggested_fix: Optional[str] = None
    confidence: float

class QualityReport(BaseModel):
    """Quality report schema"""
    dataset_id: str
    quality_score: float
    total_issues: int
    issues_by_type: Dict[str, int]
    column_stats: Dict[str, Dict[str, Any]]
    summary: Dict[str, Any]

class CleaningResult(BaseModel):
    """Cleaning result schema"""
    dataset_id: str
    original_records: int
    cleaned_records: int
    duplicates_found: int
    confidence_scores: Dict[str, Any]
    cleaning_summary: Dict[str, Any]

class DuplicateGroup(BaseModel):
    """Duplicate group schema"""
    group_id: int
    rows: List[int]
    confidence: float
    reason: str

class NormalizationResult(BaseModel):
    """Normalization result schema"""
    original_value: str
    normalized_value: str
    confidence: float
    transformation: str

class UploadResponse(BaseModel):
    """Upload response schema"""
    dataset_id: str
    filename: str
    records: int
    columns: List[str]
    uploaded_at: str
    message: str

class ProcessResponse(BaseModel):
    """Process response schema"""
    dataset_id: str
    analysis: Dict[str, Any]
    message: str

class CleanResponse(BaseModel):
    """Clean response schema"""
    dataset_id: str
    original_records: int
    cleaned_records: int
    duplicates_found: int
    removed_records: int
    confidence_scores: Dict[str, Any]
    message: str

class ReportResponse(BaseModel):
    """Report response schema"""
    dataset_id: str
    report_file: str
    report: Dict[str, Any]
    message: str

class ErrorResponse(BaseModel):
    """Error response schema"""
    error: str
    detail: Optional[str] = None
    timestamp: str