# routes/download.py
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi import BackgroundTask
import pandas as pd
import numpy as np
import json
import os
import tempfile
import traceback
from typing import Dict, Any

from routes.upload import uploaded_datasets
from services.cleaner import SimpleDataCleaner, normalize_dataframe

router = APIRouter()


def convert_numpy_types(value):
    """Convert NumPy scalars/arrays to native Python types for JSON."""
    if isinstance(value, np.integer):
        return int(value)
    elif isinstance(value, np.floating):
        return float(value)
    elif isinstance(value, np.ndarray):
        return value.tolist()
    elif isinstance(value, np.bool_):
        return bool(value)
    return value


def delete_temp_file(path: str):
    """Delete temporary file after sending response."""
    try:
        if os.path.exists(path):
            os.unlink(path)
    except Exception as e:
        print(f"Error deleting temp file {path}: {e}")


@router.get("/download/{dataset_id}/{format}")
async def download_dataset(
    dataset_id: str,
    format: str,
    data_type: str = Query("cleaned", alias="datatype"),  # cleaned | normalized | original
):
    """
    Download dataset.

    - original   -> raw upload, no changes.
    - cleaned    -> SimpleDataCleaner (only missing/blank handled, dtypes preserved).
    - normalized -> SimpleDataCleaner, then Z-score on numeric columns.

    ALWAYS starts from original uploaded data, NOT from deep-cleaned data,
    so company_name will not be converted to 0.0 unless it was already numeric
    at upload time. [web:45][web:47]
    """
    try:
        print(
            f"\nDOWNLOAD REQUEST: dataset_id={dataset_id}, format={format}, data_type={data_type}"
        )

        if dataset_id not in uploaded_datasets:
            raise HTTPException(status_code=404, detail="Dataset not found")

        dataset = uploaded_datasets[dataset_id]
        print(f"Dataset: {dataset.get('filename', 'Unknown')}")

        # 1) Always start from ORIGINAL data
        df = pd.DataFrame(dataset["data"])
        df.columns = df.columns.astype(str)

        print("Download – original dtypes:")
        print(df.dtypes)

        filename_base = dataset.get("filename", dataset_id).replace(".csv", "")

        # 2) Choose processing
        if data_type == "cleaned":
            cleaner = SimpleDataCleaner(df)
            df = cleaner.clean()
            filename = f"{filename_base}_cleaned"

        elif data_type == "normalized":
            cleaner = SimpleDataCleaner(df)
            df = cleaner.clean()
            df = normalize_dataframe(df)
            filename = f"{filename_base}_normalized"

        else:
            filename = f"{filename_base}_original"
            print("Returning original data without cleaning.")

        # 3) Validate format
        if format not in ["csv", "json"]:
            raise HTTPException(status_code=400, detail="Format must be 'csv' or 'json'")

        # 4) Save to temporary file
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=f".{format}",
            delete=False,
            encoding="utf-8",
        ) as tmp:
            tmp_path = tmp.name

            if format == "csv":
                df.to_csv(tmp, index=False)
                print(f"CSV saved to {tmp_path}")
            else:
                records = []
                for record in df.to_dict(orient="records"):
                    clean_record = {}
                    for key, value in record.items():
                        if pd.isna(value):
                            clean_record[key] = None
                        elif isinstance(value, (np.integer, np.floating)):
                            clean_record[key] = convert_numpy_types(value)
                        else:
                            clean_record[key] = str(value) if value is not None else None
                    records.append(clean_record)
                json.dump(records, tmp, indent=2)
                print(f"JSON saved to {tmp_path}")

        return FileResponse(
            tmp_path,
            filename=f"{filename}.{format}",
            media_type="application/octet-stream",
            background=BackgroundTask(delete_temp_file, tmp_path),
        )

    except HTTPException:
        raise
    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="The dataset is empty")
    except Exception as e:
        print(f"Download error: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Download failed: {str(e)}")


@router.get("/api/download/{dataset_id}/{format}")
async def download_dataset_api(
    dataset_id: str,
    format: str,
    data_type: str = Query("cleaned", alias="datatype"),
):
    """Alternative endpoint with /api prefix."""
    return await download_dataset(dataset_id, format, data_type)
