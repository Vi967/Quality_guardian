import os

class Config:
    # App settings
    APP_NAME = "AI Data Quality Guardian"
    VERSION = "1.0.0"
    DEBUG = True
    
    # File settings
    UPLOAD_FOLDER = "data/uploads"
    REPORTS_FOLDER = "reports"
    MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS = {"csv", "xlsx", "xls"}
    
    # AI Model settings
    MODEL_NAME = "all-MiniLM-L6-v2"
    SIMILARITY_THRESHOLD = 0.85
    DUPLICATE_THRESHOLD = 0.92
    
    # Quality thresholds
    QUALITY_THRESHOLDS = {
        "excellent": 90,
        "good": 70,
        "fair": 50,
        "poor": 0
    }

config = Config()