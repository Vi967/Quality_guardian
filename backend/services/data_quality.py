import pandas as pd
import numpy as np
from typing import Dict, List, Any

class DataQualityChecker:
    """Check data quality issues"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        
    def analyze_quality(self) -> Dict[str, Any]:
        """Perform comprehensive quality analysis"""
        
        issues = []
        stats = {}
        
        # Check each column for issues
        for column in self.df.columns:
            column_issues = self._check_column_quality(column)
            issues.extend(column_issues)
            
            # Calculate column statistics
            missing_values = int((self.df[column].isnull() | (self.df[column] == '')).sum())
            unique_values = int(self.df[column].nunique())
            
            # Check for null/0 values that were filled
            null_count = int((self.df[column] == 'null').sum()) if pd.api.types.is_string_dtype(self.df[column]) else 0
            zero_count = int((self.df[column] == 0).sum()) if pd.api.types.is_numeric_dtype(self.df[column]) else 0
            
            stats[column] = {
                "total_values": int(len(self.df[column])),
                "missing_values": missing_values,
                "filled_null_count": null_count,
                "filled_zero_count": zero_count,
                "unique_values": unique_values,
                "data_type": str(self.df[column].dtype)
            }
        
        # Calculate overall quality score
        quality_score = self._calculate_quality_score(issues, stats)
        
        # Convert numpy types in issues
        clean_issues = []
        for issue in issues[:50]:  # Return first 50 issues
            clean_issue = {}
            for key, value in issue.items():
                if isinstance(value, (np.integer, np.floating)):
                    clean_issue[key] = float(value) if isinstance(value, np.floating) else int(value)
                else:
                    clean_issue[key] = value
            clean_issues.append(clean_issue)
        
        # Convert issues_by_type values to int
        issues_by_type = self._group_issues_by_type(issues)
        clean_issues_by_type = {}
        for key, value in issues_by_type.items():
            clean_issues_by_type[key] = int(value)
        
        return {
            "total_issues": int(len(issues)),
            "issues_by_type": clean_issues_by_type,
            "quality_score": float(quality_score),
            "detailed_issues": clean_issues,
            "column_stats": stats,
            "summary": self._generate_summary(issues, quality_score)
        }
    
    def _check_column_quality(self, column: str) -> List[Dict[str, Any]]:
        """Check quality issues for a specific column"""
        issues = []
        col_data = self.df[column]
        
        # Check for missing values before cleaning
        missing_mask = col_data.isnull() | (col_data == '')
        missing_indices = np.where(missing_mask)[0]
        
        for idx in missing_indices[:10]:  # Limit to first 10
            issues.append({
                "row": int(idx),
                "column": column,
                "issue_type": "missing",
                "description": f"Missing value in {column} - will be filled",
                "suggested_fix": f"Will be filled with {'0' if pd.api.types.is_numeric_dtype(col_data) else 'null'}",
                "confidence": 100.0
            })
        
        # Check for invalid formats based on column name
        if "email" in column.lower():
            email_issues = self._check_email_format(col_data, column)
            issues.extend(email_issues)
        
        elif "phone" in column.lower():
            phone_issues = self._check_phone_format(col_data, column)
            issues.extend(phone_issues)
        
        elif "website" in column.lower():
            website_issues = self._check_website_format(col_data, column)
            issues.extend(website_issues)
        
        return issues
    
    def _check_email_format(self, col_data: pd.Series, column: str) -> List[Dict[str, Any]]:
        """Check email format validity"""
        issues = []
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        for idx, email in enumerate(col_data):
            if pd.notna(email) and email not in ['', 'null']:
                import re
                if not re.match(email_pattern, str(email)):
                    issues.append({
                        "row": int(idx),
                        "column": column,
                        "issue_type": "invalid_format",
                        "description": f"Invalid email format: {email}",
                        "suggested_fix": "Will be set to 'null'",
                        "confidence": 95.0
                    })
        
        return issues
    
    def _check_phone_format(self, col_data: pd.Series, column: str) -> List[Dict[str, Any]]:
        """Check phone number format"""
        issues = []
        
        for idx, phone in enumerate(col_data):
            if pd.notna(phone) and phone not in ['', 'null']:
                phone_str = str(phone)
                # Basic phone validation
                digits = sum(c.isdigit() for c in phone_str)
                if digits < 7:  # Too few digits for a phone number
                    issues.append({
                        "row": int(idx),
                        "column": column,
                        "issue_type": "invalid_format",
                        "description": f"Invalid phone format: {phone}",
                        "suggested_fix": "Will be set to 'null'",
                        "confidence": 90.0
                    })
        
        return issues
    
    def _check_website_format(self, col_data: pd.Series, column: str) -> List[Dict[str, Any]]:
        """Check website URL format"""
        issues = []
        
        for idx, website in enumerate(col_data):
            if pd.notna(website) and website not in ['', 'null']:
                website_str = str(website)
                if not website_str.startswith(('http://', 'https://', 'www.')):
                    issues.append({
                        "row": int(idx),
                        "column": column,
                        "issue_type": "invalid_format",
                        "description": f"Website missing protocol: {website}",
                        "suggested_fix": "Will add https:// prefix",
                        "confidence": 85.0
                    })
        
        return issues
    
    def _calculate_quality_score(self, issues: List[Dict], stats: Dict) -> float:
        """Calculate overall quality score (0-100)"""
        total_rows = len(self.df)
        
        if total_rows == 0:
            return 0.0
        
        # Penalty for issues
        issue_penalty = len(issues) * 0.5
        
        # Calculate score
        max_penalty = total_rows * len(self.df.columns) * 2
        total_penalty = issue_penalty
        
        if max_penalty == 0:
            return 100.0
        
        score = 100 * (1 - total_penalty / max_penalty)
        return max(0.0, min(100.0, float(score)))
    
    def _group_issues_by_type(self, issues: List[Dict]) -> Dict[str, int]:
        """Group issues by type"""
        groups = {}
        for issue in issues:
            issue_type = issue["issue_type"]
            groups[issue_type] = groups.get(issue_type, 0) + 1
        return groups
    
    def _generate_summary(self, issues: List[Dict], quality_score: float) -> Dict[str, Any]:
        """Generate quality summary"""
        total_issues = len(issues)
        
        # Determine quality level
        if quality_score >= 90:
            quality_level = "Excellent"
        elif quality_score >= 70:
            quality_level = "Good"
        elif quality_score >= 50:
            quality_level = "Fair"
        else:
            quality_level = "Poor"
        
        return {
            "quality_level": quality_level,
            "total_issues": int(total_issues),
            "cleaning_applied": "Missing values filled: categorical->null, numerical->0",
            "recommendation": self._get_recommendation(quality_score, total_issues)
        }
    
    def _get_recommendation(self, score: float, issues: int) -> str:
        """Get recommendation based on quality score"""
        if score >= 90:
            return "Data quality is excellent. Minor clean-up applied."
        elif score >= 70:
            return "Good data quality. Cleaning applied to fix issues."
        elif score >= 50:
            return "Fair data quality. Significant cleaning required and applied."
        else:
            return "Poor data quality. Extensive cleaning applied."