from fastapi import APIRouter, HTTPException
import json
import os
from datetime import datetime
from routes.upload import uploaded_datasets

router = APIRouter()

@router.get("/report/{dataset_id}")
async def generate_report(dataset_id: str):
    """Generate quality analysis report"""
    try:
        if dataset_id not in uploaded_datasets:
            raise HTTPException(status_code=404, detail="Dataset not found")
        
        dataset = uploaded_datasets[dataset_id]
        
        # Check if dataset has been processed
        if "analysis" not in dataset:
            raise HTTPException(status_code=400, detail="Dataset not processed yet")
        
        # Prepare report data
        report = {
            "report_id": f"report_{dataset_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "generated_at": datetime.now().isoformat(),
            "dataset_info": {
                "id": dataset["id"],
                "filename": dataset["filename"],
                "records": dataset["records"],
                "columns": dataset["columns"],
                "uploaded_at": dataset["uploaded_at"]
            },
            "quality_analysis": dataset.get("analysis", {}),
            "cleaning_results": dataset.get("cleaned_data", {}),
            "summary": {
                "status": "processed" if dataset.get("processed") else "uploaded",
                "has_cleaned_data": "cleaned_data" in dataset,
                "total_issues": dataset.get("analysis", {}).get("total_issues", 0),
                "quality_score": dataset.get("analysis", {}).get("quality_score", 0)
            }
        }
        
        # Save report to file
        report_file = f"reports/{dataset_id}_report.json"
        with open(report_file, "w") as f:
            json.dump(report, f, indent=2)
        
        return {
            "dataset_id": dataset_id,
            "report_file": report_file,
            "report": report,
            "message": "Report generated successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")