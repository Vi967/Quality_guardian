from fastapi import FastAPI, UploadFile, File, HTTPException, APIRouter, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.encoders import jsonable_encoder
import pandas as pd
import numpy as np
import uuid
import json
import os
from datetime import datetime
import traceback
from typing import Dict, List
from decimal import Decimal


# Create necessary directories
os.makedirs("data/uploads", exist_ok=True)
os.makedirs("reports", exist_ok=True)
os.makedirs("data/cleaned", exist_ok=True)

# Create API router with /api prefix
api_router = APIRouter(prefix="/api")

app = FastAPI(
    title="AI Data Quality Guardian",
    description="AI-powered data quality analysis for datasets",
    version="1.0.0"
)
# Compatibility endpoints (frontend calls these)
@app.post("/upload")
async def upload_compat(file: UploadFile = File(...)):
    return await upload_dataset(file)

@app.get("/health")
async def root_health():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}
# ---------- INSERT COMPATIBILITY ENDPOINTS HERE ----------
@app.post("/upload")
async def upload_compat(file: UploadFile = File(...)):
    return await upload_dataset(file)

@app.get("/health")
async def root_health():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/process/{dataset_id}")  # ← ADD THIS for /process/{id}
async def process_compat(dataset_id: str):
    return await process_dataset(dataset_id)

@app.get("/report/{dataset_id}")   # ← ADD THIS for /report/{id}
async def report_compat(dataset_id: str):
    return await generate_report(dataset_id)

# Include the API router with /api prefix
app.include_router(api_router)
@api_router.get("/history")
async def get_history():
    """Return list of uploaded datasets for History page"""
    items = []
    for ds_id, ds in datasets.items():
        items.append({
            "dataset_id": ds_id,
            "filename": ds.get("filename"),
            "records": int(ds.get("records", 0)),
            "columns": ds.get("columns", []),
            "uploaded_at": ds.get("uploaded_at"),
        })
    # latest first
    items.sort(key=lambda x: x["uploaded_at"] or "", reverse=True)
    return {"items": items}


@app.get("/history")
async def history_compat():
    """Compatibility route without /api prefix"""
    return await get_history()



# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global storage for processed data
datasets: Dict[str, Dict] = {}


class NumpyEncoder(json.JSONEncoder):
    """Custom JSON encoder for numpy types"""
    def default(self, obj):
        if isinstance(obj, (np.integer, np.int64, np.int32, np.int16, np.int8)):
            return int(obj)
        elif isinstance(obj, (np.floating, np.float64, np.float32, np.float16)):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, np.bool_):
            return bool(obj)
        elif isinstance(obj, np.datetime64):
            return str(obj)
        elif pd.isna(obj):
            return None
        elif isinstance(obj, Decimal):
            return float(obj)
        elif isinstance(obj, pd.Timestamp):
            return obj.isoformat()
        return super().default(obj)


def convert_numpy_types(obj):
    """Convert numpy types to Python native types (recursively)"""
    if isinstance(obj, dict):
        return {k: convert_numpy_types(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [convert_numpy_types(x) for x in obj]
    if isinstance(obj, (np.integer, np.int64, np.int32, np.int16, np.int8)):
        return int(obj)
    if isinstance(obj, (np.floating, np.float64, np.float32, np.float16)):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, np.bool_):
        return bool(obj)
    try:
        if pd.isna(obj):
            return None
    except Exception:
        pass
    if isinstance(obj, pd.DataFrame):
        return obj.to_dict(orient="records")
    if isinstance(obj, pd.Series):
        return obj.tolist()
    return obj


def detect_issues(df: pd.DataFrame) -> Dict:
    """Detect data quality issues with confidence scores"""
    issues = []
    total_issues = 0
    df = df.copy()

    # 1) Missing values
    for column in df.columns:
        missing_count = int(df[column].isnull().sum())
        total_rows = len(df)

        if missing_count > 0:
            missing_percentage = (missing_count / total_rows) * 100

            if missing_percentage > 50:
                confidence = 90
            elif missing_percentage > 20:
                confidence = 75
            else:
                confidence = 60

            issues.append({
                "id": len(issues) + 1,
                "row": "multiple",
                "field": str(column),
                "issue_type": "missing",
                "description": f"{missing_count} missing values ({missing_percentage:.1f}%)",
                "suggested_fix": "Fill with appropriate value (0 for numeric, 'null' for categorical)",
                "confidence": confidence,
                "severity": "high" if missing_percentage > 50 else "medium" if missing_percentage > 20 else "low"
            })
            total_issues += missing_count

    # 2) Invalid / mixed types (simple heuristic)
    for column in df.columns:
        if pd.api.types.is_string_dtype(df[column]):
            numeric_values = pd.to_numeric(df[column], errors="coerce")
            numeric_count = int(numeric_values.notna().sum())
            if 0 < numeric_count < len(df):
                issues.append({
                    "id": len(issues) + 1,
                    "row": "multiple",
                    "field": str(column),
                    "issue_type": "invalid",
                    "description": f"Mixed data types: {numeric_count} numeric-like values in string column",
                    "suggested_fix": "Convert to a consistent data type",
                    "confidence": 70,
                    "severity": "medium"
                })
                total_issues += 1

    # 3) Outliers for numeric columns
    for column in df.select_dtypes(include=[np.number]).columns:
        if df[column].notna().any():
            Q1 = float(df[column].quantile(0.25))
            Q3 = float(df[column].quantile(0.75))
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR

            outliers = df[(df[column] < lower_bound) | (df[column] > upper_bound)][column]
            outlier_count = int(len(outliers))

            if outlier_count > 0:
                outlier_percentage = (outlier_count / len(df)) * 100
                issues.append({
                    "id": len(issues) + 1,
                    "row": "multiple",
                    "field": str(column),
                    "issue_type": "outlier",
                    "description": f"{outlier_count} outliers detected ({outlier_percentage:.1f}%)",
                    "suggested_fix": "Review and handle outliers appropriately",
                    "confidence": 80,
                    "severity": "medium" if outlier_percentage < 10 else "high"
                })
                total_issues += outlier_count

    # 4) Format issues (email/date heuristic on object columns)
    for column in df.select_dtypes(include=["object"]).columns:
        sample_values = df[column].dropna().head(100).astype(str)

        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        email_matches = sample_values.str.match(email_pattern, na=False)
        if email_matches.any() and not email_matches.all():
            issues.append({
                "id": len(issues) + 1,
                "row": "multiple",
                "field": str(column),
                "issue_type": "format",
                "description": "Inconsistent email format",
                "suggested_fix": "Standardize email format",
                "confidence": 65,
                "severity": "low"
            })
            total_issues += 1

        date_pattern = r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}"
        date_matches = sample_values.str.contains(date_pattern, na=False, regex=True)
        if date_matches.any():
            issues.append({
                "id": len(issues) + 1,
                "row": "multiple",
                "field": str(column),
                "issue_type": "format",
                "description": "Date-like format detected",
                "suggested_fix": "Convert to a standard date format",
                "confidence": 60,
                "severity": "low"
            })
            total_issues += 1

    # 5) Duplicates
    duplicate_count = int(df.duplicated().sum())
    if duplicate_count > 0:
        duplicate_percentage = (duplicate_count / len(df)) * 100
        issues.append({
            "id": len(issues) + 1,
            "row": "multiple",
            "field": "all",
            "issue_type": "duplicate",
            "description": f"{duplicate_count} duplicate rows ({duplicate_percentage:.1f}%)",
            "suggested_fix": "Remove duplicate rows",
            "confidence": 95,
            "severity": "high" if duplicate_percentage > 10 else "medium"
        })
        total_issues += duplicate_count

    return {
        "total_issues": int(total_issues),
        "detailed_issues": issues,
        "issues_by_type": {
            "missing": sum(1 for i in issues if i["issue_type"] == "missing"),
            "invalid": sum(1 for i in issues if i["issue_type"] == "invalid"),
            "outlier": sum(1 for i in issues if i["issue_type"] == "outlier"),
            "format": sum(1 for i in issues if i["issue_type"] == "format"),
            "duplicate": sum(1 for i in issues if i["issue_type"] == "duplicate"),
        }
    }


def calculate_quality_score(df: pd.DataFrame, issues: Dict) -> float:
    """Calculate overall quality score (0-100)"""
    total_cells = len(df) * len(df.columns)
    missing_cells = int(df.isnull().sum().sum())
    duplicate_rows = int(df.duplicated().sum())

    completeness_score = 100 * (1 - (missing_cells / total_cells)) if total_cells > 0 else 100
    duplicate_penalty = min(30, 30 * (duplicate_rows / len(df))) if len(df) > 0 else 0
    issue_penalty = min(20, 20 * (issues["total_issues"] / (len(df) * 2))) if len(df) > 0 else 0

    quality_score = max(0, completeness_score - duplicate_penalty - issue_penalty)
    return round(float(quality_score), 2)


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Apply cleaning logic to dataframe"""
    if df.empty:
        return df

    df_cleaned = df.copy()
    df_cleaned.columns = df_cleaned.columns.astype(str)

    for column in df_cleaned.columns:
        col_data = df_cleaned[column]
        try:
            numeric_col = pd.to_numeric(col_data, errors="coerce")
            if numeric_col.notna().any():
                df_cleaned[column] = numeric_col.fillna(0)
                if str(df_cleaned[column].dtype) == "float64":
                    df_cleaned[column] = df_cleaned[column].round(6)
            else:
                df_cleaned[column] = col_data.fillna("null").astype(str)
        except Exception:
            df_cleaned[column] = col_data.fillna("null").astype(str)

    return df_cleaned


def normalize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Apply Z-score normalization to numeric columns"""
    if df.empty:
        return df

    df_normalized = df.copy()

    for column in df_normalized.columns:
        if pd.api.types.is_numeric_dtype(df_normalized[column]):
            col_data = df_normalized[column]
            std = col_data.std()
            if std and std > 0 and len(col_data.unique()) > 1:
                df_normalized[column] = (col_data - col_data.mean()) / std
            df_normalized[column] = df_normalized[column].fillna(0)

    return df_normalized


def generate_recommendations(analysis: Dict) -> List[Dict]:
    """Generate recommendations based on analysis"""
    recommendations = []

    if analysis["summary"]["missing_cells"] > 0:
        recommendations.append({
            "type": "missing_values",
            "priority": "high" if analysis["summary"]["missing_cells"] > analysis["summary"]["total_cells"] * 0.1 else "medium",
            "description": f"Found {analysis['summary']['missing_cells']} missing values",
            "action": "Use cleaning function to fill missing values",
            "confidence": 85
        })

    if analysis["summary"]["duplicate_rows"] > 0:
        recommendations.append({
            "type": "duplicates",
            "priority": "high" if analysis["summary"]["duplicate_rows"] > analysis["summary"]["total_rows"] * 0.05 else "medium",
            "description": f"Found {analysis['summary']['duplicate_rows']} duplicate rows",
            "action": "Remove duplicate rows",
            "confidence": 90
        })

    for column, stats in analysis["column_stats"].items():
        if stats.get("missing_values", 0) > 0:
            recommendations.append({
                "type": "column_issue",
                "priority": "medium",
                "description": f"Column '{column}' has {stats['missing_values']} missing values",
                "action": f"Fill missing values in '{column}' column",
                "confidence": 75
            })

    if analysis["quality_score"] < 70:
        recommendations.append({
            "type": "overall_quality",
            "priority": "high",
            "description": f"Low quality score: {analysis['quality_score']}/100",
            "action": "Apply comprehensive cleaning and normalization",
            "confidence": 80
        })

    return recommendations


# ---------- Root (non-/api) compatibility ----------
@app.get("/")
async def root():
    return {
        "message": "AI Data Quality Guardian API",
        "version": "1.0.0",
        "use_api_prefix": True,
        "endpoints": {
            "health": "GET /api/health (or /health)",
            "upload": "POST /api/upload",
            "process": "GET /api/process/{dataset_id}",
            "report": "GET /api/report/{dataset_id}",
            "download": "GET /api/download/{dataset_id}/{format}",
        }
    }


@app.get("/health")
async def root_health():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


# ---------- /api routes ----------
@api_router.get("/")
async def api_root():
    return {
        "message": "AI Data Quality Guardian API",
        "version": "1.0.0",
        "endpoints": {
            "upload": "POST /api/upload",
            "process": "GET /api/process/{dataset_id}",
            "report": "GET /api/report/{dataset_id}",
            "download": "GET /api/download/{dataset_id}/{format}",
            "health": "GET /api/health",
        }
    }


@api_router.get("/health")
async def api_health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@api_router.post("/upload")
async def upload_dataset(file: UploadFile = File(...)):
    """Upload dataset in various formats"""
    try:
        print(f"Upload request: {file.filename}")

        allowed_extensions = [".csv", ".xlsx", ".xls", ".json", ".txt", ".tsv"]
        file_extension = os.path.splitext(file.filename)[1].lower()

        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
            )

        dataset_id = str(uuid.uuid4())
        file_path = f"data/uploads/{dataset_id}{file_extension}"

        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)

        if file_extension == ".csv":
            df = pd.read_csv(file_path)
        elif file_extension in [".xlsx", ".xls"]:
            df = pd.read_excel(file_path)
        elif file_extension == ".json":
            df = pd.read_json(file_path)
        elif file_extension in [".txt", ".tsv"]:
            df = pd.read_csv(file_path, sep="\t" if file_extension == ".tsv" else None)
        else:
            df = pd.read_csv(file_path)

        # Clean column names
        df.columns = (
            df.columns.astype(str)
            .str.strip()
            .str.replace(r"[^\w\s]", "", regex=True)
            .str.replace(" ", "_")
        )

        datasets[dataset_id] = {
            "id": dataset_id,
            "filename": file.filename,
            "file_path": file_path,
            "records": int(len(df)),
            "columns": list(df.columns),
            "uploaded_at": datetime.now().isoformat(),
            "original_df": df,
        }

        # Create cleaned version immediately
        df_cleaned = clean_dataframe(df)
        cleaned_file_path = f"data/cleaned/{dataset_id}_cleaned.csv"
        df_cleaned.to_csv(cleaned_file_path, index=False)

        # Create normalized version
        df_normalized = normalize_dataframe(df_cleaned)
        normalized_file_path = f"data/cleaned/{dataset_id}_normalized.csv"
        df_normalized.to_csv(normalized_file_path, index=False)

        datasets[dataset_id]["cleaned_data"] = {
            "cleaned_file_path": cleaned_file_path,
            "normalized_file_path": normalized_file_path,
        }

        return {
            "dataset_id": dataset_id,
            "filename": file.filename,
            "records": int(len(df)),
            "columns": list(df.columns),
            "uploaded_at": datasets[dataset_id]["uploaded_at"],
            "cleaned_available": True,
            "normalized_available": True,
            "message": "Dataset uploaded successfully",
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"Upload error: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@api_router.get("/process/{dataset_id}")
async def process_dataset(dataset_id: str):
    """Process and analyze dataset quality"""
    try:
        if dataset_id not in datasets:
            raise HTTPException(status_code=404, detail="Dataset not found")

        dataset = datasets[dataset_id]
        df = dataset["original_df"]

        issues = detect_issues(df)
        quality_score = calculate_quality_score(df, issues)

        # Column statistics
        column_stats = {}
        for column in df.columns:
            col_data = df[column]
            missing_count = int(col_data.isnull().sum())

            stats = {
                "missing_values": missing_count,
                "data_type": str(col_data.dtype),
                "unique_values": int(col_data.nunique()),
            }

            if pd.api.types.is_numeric_dtype(col_data) and col_data.notna().any():
                stats.update({
                    "mean": float(col_data.mean()),
                    "std": float(col_data.std()),
                    "min": float(col_data.min()),
                    "max": float(col_data.max()),
                    "median": float(col_data.median()),
                })

            column_stats[str(column)] = stats

        analysis = {
            "total_issues": int(issues["total_issues"]),
            "issues_by_type": issues["issues_by_type"],
            "quality_score": float(quality_score),
            "column_stats": column_stats,
            "detailed_issues": issues["detailed_issues"],
            "summary": {
                "total_rows": int(len(df)),
                "total_columns": int(len(df.columns)),
                "total_cells": int(len(df) * len(df.columns)),
                "missing_cells": int(df.isnull().sum().sum()),
                "duplicate_rows": int(df.duplicated().sum()),
                "data_completeness": round(
                    float((1 - (df.isnull().sum().sum() / (len(df) * len(df.columns)))) * 100),
                    2,
                ) if len(df) > 0 else 0.0,
            },
        }

        datasets[dataset_id]["analysis"] = analysis

        response_data = {
            "dataset_id": dataset_id,
            "analysis": convert_numpy_types(analysis),
            "message": "Dataset processed successfully",
        }

        return JSONResponse(content=jsonable_encoder(response_data))

    except HTTPException:
        raise
    except Exception as e:
        print(f"Process error: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


@api_router.get("/report/{dataset_id}")
async def generate_report(dataset_id: str):
    """Generate quality analysis report"""
    try:
        if dataset_id not in datasets:
            raise HTTPException(status_code=404, detail="Dataset not found")

        dataset = datasets[dataset_id]
        if "analysis" not in dataset:
            raise HTTPException(status_code=400, detail="Dataset not processed yet")

        recommendations = generate_recommendations(dataset["analysis"])

        report = {
            "report_id": f"report_{dataset_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "generated_at": datetime.now().isoformat(),
            "dataset_info": {
                "dataset_id": dataset_id,
                "filename": dataset["filename"],
                "records": int(dataset["records"]),
                "columns": dataset["columns"],
                "uploaded_at": dataset["uploaded_at"],
            },
            "quality_analysis": convert_numpy_types(dataset["analysis"]),
            "recommendations": recommendations,
            "cleaned_data_available": "cleaned_data" in dataset,
            "normalized_data_available": "cleaned_data" in dataset,
        }

        # Save report to file
        report_file = f"reports/{dataset_id}_report.json"
        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, cls=NumpyEncoder, default=str)

        return JSONResponse(content=jsonable_encoder(report))

    except HTTPException:
        raise
    except Exception as e:
        print(f"Report error: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")


@api_router.get("/download/{dataset_id}/{format}")
async def download_dataset(
    dataset_id: str,
    format: str,
    data_type: str = Query("cleaned", description="cleaned | normalized | original"),
):
    """Download dataset in specified format"""
    try:
        if dataset_id not in datasets:
            raise HTTPException(status_code=404, detail="Dataset not found")

        dataset = datasets[dataset_id]

        # Determine file to download
        original_name = dataset["filename"]
        base_name = (
            original_name.replace(".csv", "")
            .replace(".xlsx", "")
            .replace(".xls", "")
            .replace(".json", "")
            .replace(".txt", "")
            .replace(".tsv", "")
        )

        if data_type == "normalized" and "cleaned_data" in dataset:
            file_path = dataset["cleaned_data"]["normalized_file_path"]
            out_name = f"{base_name}_normalized"
        elif data_type == "cleaned" and "cleaned_data" in dataset:
            file_path = dataset["cleaned_data"]["cleaned_file_path"]
            out_name = f"{base_name}_cleaned"
        else:
            file_path = dataset["file_path"]
            out_name = f"{base_name}_original"

        if format not in ["csv", "json"]:
            raise HTTPException(status_code=400, detail="Format must be 'csv' or 'json'")

        # Load data
        if file_path.endswith(".csv"):
            df = pd.read_csv(file_path)
        elif file_path.endswith(".xlsx") or file_path.endswith(".xls"):
            df = pd.read_excel(file_path)
        elif file_path.endswith(".json"):
            df = pd.read_json(file_path)
        else:
            df = pd.read_csv(file_path)

        output_file = f"reports/{out_name}.{format}"

        if format == "csv":
            df.to_csv(output_file, index=False)
        else:
            records = []
            for record in df.to_dict(orient="records"):
                clean_record = {}
                for k, v in record.items():
                    if pd.isna(v):
                        clean_record[k] = None
                    elif isinstance(v, (np.integer, np.floating, np.bool_)) or isinstance(v, np.ndarray):
                        clean_record[k] = convert_numpy_types(v)
                    else:
                        clean_record[k] = str(v) if v is not None else None
                records.append(clean_record)

            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(records, f, indent=2, cls=NumpyEncoder, default=str)

        return FileResponse(
            output_file,
            filename=f"{out_name}.{format}",
            media_type="application/octet-stream",
        )

    except HTTPException:
        raise
    except Exception as e:
        print(f"Download error: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Download failed: {str(e)}")


# Include the API router with /api prefix
app.include_router(api_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
