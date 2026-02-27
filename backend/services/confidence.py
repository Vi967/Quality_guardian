import pandas as pd
import numpy as np
from typing import Dict, List, Any

class ConfidenceCalculator:
    """Calculate confidence scores for data corrections"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
    
    def calculate_confidence(self, df: pd.DataFrame = None) -> Dict[str, Any]:
        """Calculate confidence scores for the dataset"""
        if df is None:
            df = self.df
        
        confidence_scores = {
            "overall_confidence": 0.0,
            "column_confidences": {},
            "row_confidences": [],
            "summary": {}
        }
        
        # Calculate confidence for each column
        for column in df.columns:
            col_confidence = self._calculate_column_confidence(df[column], column)
            confidence_scores["column_confidences"][column] = col_confidence
        
        # Calculate row-level confidence
        for idx, row in df.iterrows():
            row_confidence = self._calculate_row_confidence(row)
            confidence_scores["row_confidences"].append({
                "row": int(idx),
                "confidence": row_confidence
            })
        
        # Calculate overall confidence
        if confidence_scores["column_confidences"]:
            overall = np.mean(list(confidence_scores["column_confidences"].values()))
            confidence_scores["overall_confidence"] = round(overall, 2)
        
        # Generate summary
        confidence_scores["summary"] = self._generate_confidence_summary(confidence_scores)
        
        return confidence_scores
    
    def _calculate_column_confidence(self, column_data: pd.Series, column_name: str) -> float:
        """Calculate confidence score for a column"""
        if len(column_data) == 0:
            return 0.0
        
        scores = []
        
        # Score based on completeness
        completeness = 1.0 - (column_data.isnull().sum() / len(column_data))
        scores.append(completeness * 0.4)  # 40% weight
        
        # Score based on format validity
        format_score = self._calculate_format_confidence(column_data, column_name)
        scores.append(format_score * 0.3)  # 30% weight
        
        # Score based on uniqueness (for certain columns)
        uniqueness_score = self._calculate_uniqueness_confidence(column_data, column_name)
        scores.append(uniqueness_score * 0.3)  # 30% weight
        
        # Calculate final score
        final_score = sum(scores) * 100
        return round(max(0.0, min(100.0, final_score)), 2)
    
    def _calculate_format_confidence(self, column_data: pd.Series, column_name: str) -> float:
        """Calculate confidence based on data format"""
        col_lower = column_name.lower()
        
        if 'email' in col_lower:
            return self._validate_emails(column_data)
        elif 'phone' in col_lower:
            return self._validate_phones(column_data)
        elif 'website' in col_lower:
            return self._validate_websites(column_data)
        
        return 0.8  # Default score for other columns
    
    def _validate_emails(self, emails: pd.Series) -> float:
        """Validate email format"""
        if len(emails) == 0:
            return 0.0
        
        valid_count = 0
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        for email in emails:
            if pd.notna(email):
                import re
                if re.match(email_pattern, str(email)):
                    valid_count += 1
        
        return valid_count / len(emails)
    
    def _validate_phones(self, phones: pd.Series) -> float:
        """Validate phone format"""
        if len(phones) == 0:
            return 0.0
        
        valid_count = 0
        
        for phone in phones:
            if pd.notna(phone):
                phone_str = str(phone)
                digits = sum(c.isdigit() for c in phone_str)
                if digits >= 7:  # Minimum digits for a phone number
                    valid_count += 1
        
        return valid_count / len(phones)
    
    def _validate_websites(self, websites: pd.Series) -> float:
        """Validate website format"""
        if len(websites) == 0:
            return 0.0
        
        valid_count = 0
        
        for website in websites:
            if pd.notna(website):
                website_str = str(website)
                if website_str.startswith(('http://', 'https://', 'www.')):
                    valid_count += 1
        
        return valid_count / len(websites)
    
    def _calculate_uniqueness_confidence(self, column_data: pd.Series, column_name: str) -> float:
        """Calculate confidence based on uniqueness"""
        col_lower = column_name.lower()
        
        # Some columns should be unique (emails, IDs)
        if any(keyword in col_lower for keyword in ['email', 'id', 'account']):
            unique_count = column_data.nunique()
            total_count = len(column_data.dropna())
            
            if total_count > 0:
                uniqueness = unique_count / total_count
                return uniqueness
        
        return 0.8  # Default score for non-unique columns
    
    def _calculate_row_confidence(self, row: pd.Series) -> float:
        """Calculate confidence score for a row"""
        if len(row) == 0:
            return 0.0
        
        # Score based on number of non-null values
        non_null_count = row.notnull().sum()
        completeness = non_null_count / len(row)
        
        return round(completeness * 100, 2)
    
    def _generate_confidence_summary(self, confidence_data: Dict) -> Dict[str, Any]:
        """Generate summary of confidence scores"""
        overall = confidence_data["overall_confidence"]
        
        # Determine confidence level
        if overall >= 90:
            level = "Excellent"
        elif overall >= 70:
            level = "Good"
        elif overall >= 50:
            level = "Fair"
        else:
            level = "Poor"
        
        # Find strongest and weakest columns
        column_scores = confidence_data["column_confidences"]
        
        if column_scores:
            strongest = max(column_scores.items(), key=lambda x: x[1])
            weakest = min(column_scores.items(), key=lambda x: x[1])
        else:
            strongest = ("None", 0)
            weakest = ("None", 0)
        
        return {
            "confidence_level": level,
            "strongest_column": {
                "name": strongest[0],
                "score": strongest[1]
            },
            "weakest_column": {
                "name": weakest[0],
                "score": weakest[1]
            },
            "recommendation": self._get_confidence_recommendation(overall)
        }
    
    def _get_confidence_recommendation(self, score: float) -> str:
        """Get recommendation based on confidence score"""
        if score >= 90:
            return "High confidence in data quality. Ready for use."
        elif score >= 70:
            return "Good confidence. Minor verification recommended."
        elif score >= 50:
            return "Moderate confidence. Review and verification needed."
        else:
            return "Low confidence. Extensive review and cleaning required."