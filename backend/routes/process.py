from fastapi import APIRouter, HTTPException
from services.data_quality import DataQualityChecker
from services.csv_loader import CSVLoader
import pandas as pd
from routes.upload import uploaded_datasets

router = APIRouter()

@router.get("/process/{dataset_id}")
async def process_dataset(dataset_id: str):
    """Process and analyze dataset quality"""
    try:
        if dataset_id not in uploaded_datasets:
            raise HTTPException(status_code=404, detail="Dataset not found")
        
        dataset = uploaded_datasets[dataset_id]
        df = pd.DataFrame(dataset["data"])
        
        # Load and analyze data quality
        quality_checker = DataQualityChecker(df)
        analysis = quality_checker.analyze_quality()
        
        # Update dataset with analysis results
        uploaded_datasets[dataset_id]["analysis"] = analysis
        uploaded_datasets[dataset_id]["processed"] = True
        
        return {
            "dataset_id": dataset_id,
            "analysis": analysis,
            "message": "Dataset processed successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")