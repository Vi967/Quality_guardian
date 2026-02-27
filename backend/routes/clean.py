# routes/clean.py
from fastapi import APIRouter, HTTPException
import pandas as pd

from routes.upload import uploaded_datasets
from services.advanced_cleaner import DataCleaner      # your existing aggressive cleaner
from services.normalizer import DataNormalizer
from services.duplicate import DuplicateDetector
from services.confidence import ConfidenceCalculator

router = APIRouter()


@router.post("/clean/{dataset_id}")
async def clean_dataset(dataset_id: str):
    """
    Deep clean / normalize dataset for internal analysis.

    IMPORTANT:
    - This endpoint CAN change company names, industries, job titles, etc.
    - Do NOT use its output when you want to preserve original values
      in downloaded files.
    """
    try:
        if dataset_id not in uploaded_datasets:
            raise HTTPException(status_code=404, detail="Dataset not found")

        dataset = uploaded_datasets[dataset_id]
        df = pd.DataFrame(dataset["data"])

        normalizer = DataNormalizer(df)
        cleaner = DataCleaner(df)  # aggressive cleaner (with pd.to_numeric etc.)
        duplicate_detector = DuplicateDetector(df)
        confidence_calc = ConfidenceCalculator(df)

        cleaned_df = df.copy()

        # Normalization (changes values)
        if "company_name" in cleaned_df.columns:
            cleaned_df = normalizer.normalize_company_names(cleaned_df)

        if "industry" in cleaned_df.columns:
            cleaned_df = normalizer.normalize_industries(cleaned_df)

        if "title" in cleaned_df.columns:
            cleaned_df = normalizer.normalize_job_titles(cleaned_df)

        # Aggressive cleaning (may change dtypes and values)
        cleaned_df = cleaner.clean_all(cleaned_df)

        duplicates = duplicate_detector.find_duplicates(cleaned_df)
        confidence_scores = confidence_calc.calculate_confidence(cleaned_df)

        uploaded_datasets[dataset_id]["cleaned_data"] = {
            "data": cleaned_df.to_dict(orient="records"),
            "duplicates": duplicates,
            "confidence_scores": confidence_scores,
            "cleaned_columns": list(cleaned_df.columns),
        }

        original_count = len(df)
        cleaned_count = len(cleaned_df)
        duplicates_count = len(duplicates)

        return {
            "dataset_id": dataset_id,
            "original_records": original_count,
            "cleaned_records": cleaned_count,
            "duplicates_found": duplicates_count,
            "removed_records": original_count - cleaned_count,
            "confidence_scores": confidence_scores,
            "message": "Dataset cleaned successfully",
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Cleaning failed: {str(e)}")
