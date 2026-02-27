import pandas as pd
import numpy as np
from typing import List, Dict, Any

class DuplicateDetector:
    """Detect duplicate records"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
    
    def find_duplicates(self) -> List[Dict[str, Any]]:
        """Find duplicate records"""
        duplicates = []
        
        # Check for exact duplicates
        exact_duplicates = self.df[self.df.duplicated(keep='first')]
        
        for idx, row in exact_duplicates.iterrows():
            duplicates.append({
                "row": int(idx),
                "type": "exact",
                "confidence": 100.0,
                "matching_columns": list(self.df.columns),
                "description": "Exact duplicate found"
            })
        
        # Check for fuzzy duplicates in key columns
        key_columns = self._identify_key_columns()
        
        for col in key_columns:
            if col in self.df.columns:
                col_duplicates = self._find_column_duplicates(col)
                duplicates.extend(col_duplicates)
        
        # Convert numpy types
        clean_duplicates = []
        for dup in duplicates:
            clean_dup = {}
            for key, value in dup.items():
                if isinstance(value, (np.integer, np.floating)):
                    clean_dup[key] = float(value) if isinstance(value, np.floating) else int(value)
                elif isinstance(value, list):
                    clean_dup[key] = [str(v) if isinstance(v, (np.integer, np.floating)) else v for v in value]
                else:
                    clean_dup[key] = value
            clean_duplicates.append(clean_dup)
        
        return clean_duplicates
    
    def _identify_key_columns(self) -> List[str]:
        """Identify key columns for duplicate detection"""
        key_columns = []
        
        for col in self.df.columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in ['email', 'name', 'phone', 'id', 'company']):
                key_columns.append(col)
        
        return key_columns
    
    def _find_column_duplicates(self, column: str) -> List[Dict[str, Any]]:
        """Find duplicates in a specific column"""
        duplicates = []
        col_data = self.df[column]
        
        # Find duplicate values
        value_counts = col_data.value_counts()
        duplicate_values = value_counts[value_counts > 1].index
        
        for value in duplicate_values:
            if pd.notna(value) and value != "":
                duplicate_indices = self.df[self.df[column] == value].index.tolist()
                
                if len(duplicate_indices) > 1:
                    # Report all but the first occurrence as duplicates
                    for idx in duplicate_indices[1:]:
                        duplicates.append({
                            "row": int(idx),
                            "type": "column_duplicate",
                            "confidence": 95.0,
                            "column": column,
                            "value": str(value),
                            "description": f"Duplicate value '{value}' in column {column}"
                        })
        
        return duplicates