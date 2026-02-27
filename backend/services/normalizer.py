import pandas as pd
import numpy as np
from typing import Dict, List, Any
from sklearn.preprocessing import StandardScaler

class DataNormalizer:
    """Normalize data values with Z-score standardization"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.scaler = StandardScaler()
        
        # Industry mapping
        self.industry_mapping = {
            'tech': 'Technology',
            'it': 'Technology',
            'software': 'Technology',
            'saas': 'Technology',
            'finance': 'Finance',
            'banking': 'Finance',
            'insurance': 'Finance',
            'healthcare': 'Healthcare',
            'medical': 'Healthcare',
            'hospital': 'Healthcare',
            'retail': 'Retail',
            'ecommerce': 'Retail',
            'manufacturing': 'Manufacturing',
            'production': 'Manufacturing',
            'education': 'Education',
            'school': 'Education',
            'consulting': 'Consulting',
            'marketing': 'Marketing',
            'advertising': 'Marketing',
            'real estate': 'Real Estate',
            'property': 'Real Estate',
            'transportation': 'Transportation',
            'logistics': 'Transportation'
        }
        
        # Job title mapping
        self.title_mapping = {
            'ceo': 'Chief Executive Officer',
            'cto': 'Chief Technology Officer',
            'cfo': 'Chief Financial Officer',
            'cmo': 'Chief Marketing Officer',
            'vp': 'Vice President',
            'director': 'Director',
            'manager': 'Manager',
            'engineer': 'Engineer',
            'developer': 'Developer',
            'analyst': 'Analyst',
            'sales': 'Sales',
            'marketing': 'Marketing',
            'consultant': 'Consultant',
            'associate': 'Associate'
        }
    
    def normalize_numerical_columns(self) -> pd.DataFrame:
        """Apply Z-score normalization to numerical columns"""
        df = self.df.copy()
        
        # Identify numerical columns
        numerical_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        # Remove columns that shouldn't be normalized (like IDs, counts less than 5 unique values)
        exclude_cols = []
        for col in numerical_cols:
            if df[col].nunique() <= 5:
                exclude_cols.append(col)
        
        numerical_cols = [col for col in numerical_cols if col not in exclude_cols]
        
        if numerical_cols:
            # Apply Z-score normalization
            df[numerical_cols] = self.scaler.fit_transform(df[numerical_cols])
            
            # Add normalized columns
            for col in numerical_cols:
                df[f'{col}_zscore'] = df[col]
                df[f'{col}_normalized'] = self._scale_to_range(df[col], -1, 1)
        
        return df
    
    def normalize_company_names(self) -> pd.DataFrame:
        """Normalize company names"""
        df = self.df.copy()
        
        if 'company_name' in df.columns:
            df['company_name_normalized'] = df['company_name'].apply(
                lambda x: self._normalize_company_name(x) if pd.notna(x) else x
            )
        
        return df
    
    def normalize_industries(self) -> pd.DataFrame:
        """Normalize industry names"""
        df = self.df.copy()
        
        if 'industry' in df.columns:
            df['industry_normalized'] = df['industry'].apply(
                lambda x: self._normalize_industry(x) if pd.notna(x) else x
            )
        
        return df
    
    def normalize_job_titles(self) -> pd.DataFrame:
        """Normalize job titles"""
        df = self.df.copy()
        
        if 'title' in df.columns:
            df['title_normalized'] = df['title'].apply(
                lambda x: self._normalize_title(x) if pd.notna(x) else x
            )
        
        return df
    
    def _scale_to_range(self, series: pd.Series, min_val: float, max_val: float) -> pd.Series:
        """Scale values to a specific range"""
        if len(series) == 0:
            return series
        
        series_min = series.min()
        series_max = series.max()
        
        if series_max == series_min:
            return pd.Series([0] * len(series), index=series.index)
        
        scaled = ((series - series_min) / (series_max - series_min)) * (max_val - min_val) + min_val
        return scaled.round(4)
    
    def _normalize_company_name(self, name: Any) -> Any:
        """Normalize company name"""
        if not isinstance(name, str):
            return name
        
        # Remove common suffixes and extra whitespace
        name = name.strip()
        suffixes = ['Inc', 'Inc.', 'LLC', 'Ltd', 'Ltd.', 'Corp', 'Corp.', 'Company', 'Co', 'Corporation']
        
        for suffix in suffixes:
            pattern = f'\\s+{suffix}(?:\\s+|$|\\.)'
            name = pd.Series([name]).str.replace(pattern, '', regex=True).iloc[0]
            pattern = f',\\s*{suffix}(?:\\s+|$|\\.)'
            name = pd.Series([name]).str.replace(pattern, '', regex=True).iloc[0]
        
        return name.title()
    
    def _normalize_industry(self, industry: Any) -> Any:
        """Normalize industry name"""
        if not isinstance(industry, str):
            return industry
        
        industry_lower = industry.lower().strip()
        
        # Check direct mapping
        for key, value in self.industry_mapping.items():
            if key in industry_lower:
                return value
        
        # Try to match based on keywords
        if any(word in industry_lower for word in ['tech', 'software', 'computer', 'data', 'ai']):
            return 'Technology'
        elif any(word in industry_lower for word in ['bank', 'finance', 'investment', 'wealth']):
            return 'Finance'
        elif any(word in industry_lower for word in ['health', 'medical', 'hospital', 'clinic']):
            return 'Healthcare'
        elif any(word in industry_lower for word in ['retail', 'shop', 'store', 'e-commerce']):
            return 'Retail'
        elif any(word in industry_lower for word in ['manufactur', 'factory', 'production']):
            return 'Manufacturing'
        
        return industry.title()
    
    def _normalize_title(self, title: Any) -> Any:
        """Normalize job title"""
        if not isinstance(title, str):
            return title
        
        title_lower = title.lower().strip()
        
        # Check for direct mappings
        for key, value in self.title_mapping.items():
            if key == title_lower or f' {key} ' in f' {title_lower} ':
                return value
        
        # Extract department
        departments = {
            'sales': 'Sales',
            'marketing': 'Marketing',
            'engineering': 'Engineering',
            'product': 'Product',
            'finance': 'Finance',
            'hr': 'Human Resources',
            'it': 'IT',
            'operations': 'Operations',
            'customer': 'Customer Success',
            'support': 'Support'
        }
        
        for dept_key, dept_value in departments.items():
            if dept_key in title_lower:
                # Try to extract the role
                if 'manager' in title_lower:
                    return f'{dept_value} Manager'
                elif 'director' in title_lower:
                    return f'{dept_value} Director'
                elif 'vp' in title_lower or 'vice president' in title_lower:
                    return f'Vice President of {dept_value}'
                elif 'head' in title_lower:
                    return f'Head of {dept_value}'
                elif 'lead' in title_lower:
                    return f'{dept_value} Lead'
                else:
                    return f'{dept_value} Professional'
        
        return title.title()