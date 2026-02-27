from fastapi import APIRouter, UploadFile, File, HTTPException
import pandas as pd
import uuid
import os
from datetime import datetime
from pathlib import Path
import traceback
from typing import Dict, Any

router = APIRouter()

# Store uploaded datasets in memory
uploaded_datasets: Dict[str, Dict[str, Any]] = {}

# Supported file formats with their extensions
SUPPORTED_FORMATS = {
    'csv': {'ext': ['.csv'], 'reader': lambda f: pd.read_csv(f)},
    'excel': {'ext': ['.xlsx', '.xls', '.xlsm'], 'reader': lambda f: pd.read_excel(f, engine='openpyxl' if f.endswith('.xlsx') else 'xlrd')},
    'json': {'ext': ['.json'], 'reader': lambda f: pd.read_json(f)},
    'parquet': {'ext': ['.parquet'], 'reader': lambda f: pd.read_parquet(f)},
    'feather': {'ext': ['.feather'], 'reader': lambda f: pd.read_feather(f)},
    'tsv': {'ext': ['.tsv', '.tab'], 'reader': lambda f: pd.read_csv(f, sep='\t')},
    'txt': {'ext': ['.txt'], 'reader': lambda f: pd.read_csv(f, sep=None, engine='python')}
}

def detect_file_format(filename: str) -> str:
    """Detect file format from extension"""
    ext = Path(filename).suffix.lower()
    for format_name, format_info in SUPPORTED_FORMATS.items():
        if ext in format_info['ext']:
            return format_name
    return None

def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply cleaning logic to dataframe with intelligent type detection
    """
    if df.empty:
        return df
    
    df_cleaned = df.copy()
    
    # Convert column names to strings
    df_cleaned.columns = df_cleaned.columns.astype(str)
    
    for column in df_cleaned.columns:
        # Try to infer the data type
        col_data = df_cleaned[column]
        
        # Check if it's numeric (int or float)
        try:
            # Try to convert to numeric
            numeric_col = pd.to_numeric(col_data, errors='coerce')
            if numeric_col.notna().any():
                # It's numeric
                df_cleaned[column] = numeric_col.fillna(0)
                # Round floats for cleaner output
                if df_cleaned[column].dtype == 'float64':
                    df_cleaned[column] = df_cleaned[column].round(6)
            else:
                # It's categorical/text
                df_cleaned[column] = col_data.fillna('null').astype(str)
        except:
            # If conversion fails, treat as categorical/text
            df_cleaned[column] = col_data.fillna('null').astype(str)
    
    return df_cleaned

def normalize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply Z-score normalization to numeric columns only
    """
    if df.empty:
        return df
    
    df_normalized = df.copy()
    
    for column in df_normalized.columns:
        if pd.api.types.is_numeric_dtype(df_normalized[column]):
            col_data = df_normalized[column]
            if col_data.std() > 0 and len(col_data.unique()) > 1:
                df_normalized[column] = (col_data - col_data.mean()) / col_data.std()
            # Fill any remaining NaN
            df_normalized[column] = df_normalized[column].fillna(0)
    
    return df_normalized

@router.post("/upload")
async def upload_dataset(file: UploadFile = File(...)):
    """Upload dataset in various formats"""
    try:
        print(f"Upload request received: {file.filename}")
        
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        # Detect file format
        file_format = detect_file_format(file.filename)
        if not file_format:
            supported_exts = []
            for fmt_info in SUPPORTED_FORMATS.values():
                supported_exts.extend(fmt_info['ext'])
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported file format. Supported formats: {', '.join(sorted(set(supported_exts)))}"
            )
        
        # Generate unique ID
        dataset_id = str(uuid.uuid4())
        original_ext = Path(file.filename).suffix
        file_path = f"data/uploads/{dataset_id}{original_ext}"
        
        # Ensure upload directory exists
        os.makedirs("data/uploads", exist_ok=True)
        os.makedirs("data/cleaned", exist_ok=True)
        
        # Save file
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Read file based on format
        try:
            df = SUPPORTED_FORMATS[file_format]['reader'](file_path)
        except Exception as read_error:
            # Try alternative reading methods for text files
            try:
                if file_format in ['csv', 'tsv', 'txt']:
                    encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
                    for encoding in encodings:
                        try:
                            if file_format == 'tsv':
                                df = pd.read_csv(file_path, sep='\t', encoding=encoding)
                            elif file_format == 'txt':
                                df = pd.read_csv(file_path, sep=None, engine='python', encoding=encoding)
                            else:
                                df = pd.read_csv(file_path, encoding=encoding)
                            print(f"Successfully read with {encoding} encoding")
                            break
                        except:
                            continue
                    else:
                        raise read_error
                else:
                    raise read_error
            except:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Could not read {file_format.upper()} file. Error: {str(read_error)}"
                )
        
        if df.empty:
            raise HTTPException(status_code=400, detail="Uploaded file is empty")
        
        print(f"File loaded successfully: {df.shape[0]} rows, {df.shape[1]} columns")
        
        # Clean column names (remove spaces, special characters)
        df.columns = df.columns.str.strip().str.replace(r'[^\w\s]', '', regex=True).str.replace(' ', '_')
        
        # Store dataset info
        uploaded_datasets[dataset_id] = {
            "id": dataset_id,
            "filename": file.filename,
            "original_filename": file.filename,
            "file_path": file_path,
            "file_format": file_format,
            "records": len(df),
            "columns": list(df.columns),
            "column_types": {col: str(dtype) for col, dtype in df.dtypes.items()},
            "uploaded_at": datetime.now().isoformat(),
            "data": df.to_dict(orient="records"),
            "file_size": len(content),
            "stats": {
                "missing_values": df.isnull().sum().sum(),
                "total_cells": df.size,
                "numeric_columns": len(df.select_dtypes(include=['number']).columns),
                "text_columns": len(df.select_dtypes(include=['object']).columns),
                "date_columns": len(df.select_dtypes(include=['datetime']).columns)
            }
        }
        
        # Create a cleaned version with null handling
        df_cleaned = clean_dataframe(df)
        
        cleaned_file_path = f"data/cleaned/{dataset_id}_cleaned.csv"
        df_cleaned.to_csv(cleaned_file_path, index=False)
        
        uploaded_datasets[dataset_id]["cleaned_data"] = {
            "cleaned_file_path": cleaned_file_path,
            "data": df_cleaned.to_dict(orient="records")
        }
        
        # Create normalized version
        df_normalized = normalize_dataframe(df_cleaned)
        normalized_file_path = f"data/cleaned/{dataset_id}_normalized.csv"
        df_normalized.to_csv(normalized_file_path, index=False)
        
        uploaded_datasets[dataset_id]["cleaned_data"]["normalized_file_path"] = normalized_file_path
        uploaded_datasets[dataset_id]["cleaned_data"]["normalized_data"] = df_normalized.to_dict(orient="records")
        
        print(f"Dataset stored with ID: {dataset_id}")
        
        return {
            "dataset_id": dataset_id,
            "filename": file.filename,
            "file_format": file_format,
            "records": len(df),
            "columns": list(df.columns),
            "uploaded_at": uploaded_datasets[dataset_id]["uploaded_at"],
            "file_size": len(content),
            "stats": uploaded_datasets[dataset_id]["stats"],
            "message": f"Dataset uploaded successfully as {file_format.upper()}",
            "cleaned_available": True,
            "normalized_available": True
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Upload error: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/upload/formats")
async def get_supported_formats():
    """Get list of supported file formats"""
    formats_info = []
    for format_name, format_info in SUPPORTED_FORMATS.items():
        formats_info.append({
            "format": format_name.upper(),
            "extensions": format_info['ext'],
            "description": get_format_description(format_name)
        })
    
    return {
        "supported_formats": formats_info,
        "total_formats": len(SUPPORTED_FORMATS)
    }

def get_format_description(format_name: str) -> str:
    """Get description for a file format"""
    descriptions = {
        'csv': 'Comma Separated Values (tabular data)',
        'excel': 'Microsoft Excel spreadsheet (XLSX, XLS)',
        'json': 'JavaScript Object Notation (structured data)',
        'parquet': 'Apache Parquet (columnar storage format)',
        'feather': 'Feather (fast binary columnar serialization)',
        'tsv': 'Tab Separated Values',
        'txt': 'Text files with various delimiters'
    }
    return descriptions.get(format_name, "Data file format")

@router.get("/upload/datasets")
async def list_uploaded_datasets():
    """List all uploaded datasets"""
    datasets_list = []
    for dataset_id, dataset in uploaded_datasets.items():
        datasets_list.append({
            "dataset_id": dataset_id,
            "filename": dataset.get("filename"),
            "file_format": dataset.get("file_format", "unknown"),
            "records": dataset.get("records", 0),
            "columns": len(dataset.get("columns", [])),
            "uploaded_at": dataset.get("uploaded_at"),
            "has_cleaned": "cleaned_data" in dataset,
            "has_normalized": "cleaned_data" in dataset and "normalized_data" in dataset["cleaned_data"]
        })
    
    return {
        "total_datasets": len(datasets_list),
        "datasets": datasets_list
    }

@router.get("/upload/dataset/{dataset_id}")
async def get_dataset_info(dataset_id: str):
    """Get detailed information about a specific dataset"""
    if dataset_id not in uploaded_datasets:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    dataset = uploaded_datasets[dataset_id]
    
    return {
        "dataset_id": dataset_id,
        "filename": dataset.get("filename"),
        "file_format": dataset.get("file_format", "unknown"),
        "file_path": dataset.get("file_path"),
        "records": dataset.get("records", 0),
        "columns": dataset.get("columns", []),
        "column_types": dataset.get("column_types", {}),
        "uploaded_at": dataset.get("uploaded_at"),
        "file_size": dataset.get("file_size", 0),
        "stats": dataset.get("stats", {}),
        "has_cleaned_data": "cleaned_data" in dataset,
        "has_normalized_data": "cleaned_data" in dataset and "normalized_data" in dataset["cleaned_data"]
    }

# Export the datasets for other modules
def get_uploaded_datasets():
    return uploaded_datasets