import pandas as pd
import numpy as np
from typing import Dict, List, Any

class SemanticMerger:
    """Merge similar records using semantic matching"""
    
    def __init__(self):
        # Simple word similarity (for demo)
        # In production, use sentence-transformers
        self.common_words = {
            'company', 'inc', 'ltd', 'corp', 'llc', 'group',
            'technologies', 'solutions', 'services', 'systems'
        }
    
    def merge_similar_records(self, df: pd.DataFrame, 
                            similarity_threshold: float = 0.8) -> pd.DataFrame:
        """Merge semantically similar records"""
        if len(df) < 2:
            return df
        
        merged_df = df.copy()
        
        # Identify key columns for matching
        key_columns = self._identify_key_columns(df)
        
        # Find similar records
        similar_groups = self._find_similar_groups(df, key_columns, similarity_threshold)
        
        # Merge similar groups
        for group in similar_groups:
            if len(group) > 1:
                merged_df = self._merge_group(merged_df, group)
        
        return merged_df
    
    def _identify_key_columns(self, df: pd.DataFrame) -> List[str]:
        """Identify columns useful for semantic matching"""
        key_columns = []
        
        for col in df.columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in 
                  ['name', 'company', 'title', 'industry', 'description']):
                key_columns.append(col)
        
        return key_columns
    
    def _find_similar_groups(self, df: pd.DataFrame, key_columns: List[str],
                           threshold: float) -> List[List[int]]:
        """Find groups of similar records"""
        groups = []
        processed = set()
        
        for i in range(len(df)):
            if i in processed:
                continue
            
            current_group = [i]
            
            for j in range(i + 1, len(df)):
                if j in processed:
                    continue
                
                similarity = self._calculate_similarity(df.iloc[i], df.iloc[j], key_columns)
                
                if similarity >= threshold:
                    current_group.append(j)
                    processed.add(j)
            
            if len(current_group) > 1:
                groups.append(current_group)
                processed.add(i)
        
        return groups
    
    def _calculate_similarity(self, row1: pd.Series, row2: pd.Series,
                            key_columns: List[str]) -> float:
        """Calculate similarity between two rows"""
        if len(key_columns) == 0:
            return 0.0
        
        similarities = []
        
        for col in key_columns:
            if col in row1.index and col in row2.index:
                val1 = str(row1[col]) if pd.notna(row1[col]) else ""
                val2 = str(row2[col]) if pd.notna(row2[col]) else ""
                
                if val1 and val2:
                    sim = self._text_similarity(val1, val2)
                    similarities.append(sim)
        
        if not similarities:
            return 0.0
        
        return np.mean(similarities)
    
    def _text_similarity(self, text1: str, text2: str) -> float:
        """Calculate text similarity (simplified version)"""
        # Convert to lowercase and split into words
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        # Remove common words
        words1 = words1 - self.common_words
        words2 = words2 - self.common_words
        
        if not words1 or not words2:
            return 0.0
        
        # Calculate Jaccard similarity
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        if union == 0:
            return 0.0
        
        return intersection / union
    
    def _merge_group(self, df: pd.DataFrame, group_indices: List[int]) -> pd.DataFrame:
        """Merge a group of similar records"""
        if len(group_indices) < 2:
            return df
        
        # Create merged row by taking non-null values
        group_rows = df.iloc[group_indices]
        merged_row = {}
        
        for col in df.columns:
            # Get all non-null values for this column
            values = group_rows[col].dropna().unique()
            
            if len(values) == 0:
                merged_row[col] = np.nan
            elif len(values) == 1:
                merged_row[col] = values[0]
            else:
                # Multiple values - take the most frequent or first
                merged_row[col] = values[0]
        
        # Remove original rows and add merged row
        df_clean = df.drop(index=group_indices).reset_index(drop=True)
        merged_df = pd.concat([df_clean, pd.DataFrame([merged_row])], ignore_index=True)
        
        return merged_df