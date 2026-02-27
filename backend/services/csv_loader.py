import pandas as pd
import numpy as np
from typing import Dict, List, Any

class CSVLoader:
    """Load and validate CSV data"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        
    def load_data(self) -> pd.DataFrame:
        """Load CSV file into DataFrame"""
        try:
            df = pd.read_csv(self.file_path)
            return df
        except Exception as e:
            raise Exception(f"Failed to load CSV: {str(e)}")
    
    def validate_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate dataset structure and content"""
        validation_results = {
            "has_company_data": False,
            "has_people_data": False,
            "required_columns_missing": [],
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "sample_data": []
        }
        
        # Check for company columns
        company_columns = ["company_name", "website", "industry", "country"]
        found_company = any(col in df.columns for col in company_columns)
        validation_results["has_company_data"] = found_company
        
        # Check for people columns
        people_columns = ["name", "title", "email", "phone"]
        found_people = any(col in df.columns for col in people_columns)
        validation_results["has_people_data"] = found_people
        
        # Get sample data
        if len(df) > 0:
            validation_results["sample_data"] = df.head(3).to_dict(orient="records")
        
        return validation_results