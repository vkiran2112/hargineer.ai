"""
Lab Technician Persona API Endpoints
Simplified version for initial testing
"""
 
from fastapi import APIRouter
 
router = APIRouter()
 
 
@router.get("/queue")
async def get_processing_queue():
    """Get sample processing queue"""
    return {
        "queue": [
            {"id": "SAMPLE-1", "patient": "PT-2891", "test": "Coagulation Panel", "status": "processing"},
            {"id": "SAMPLE-2", "patient": "PT-5621", "test": "Lipid Panel", "status": "received"}
        ]
    }
 
 
@router.post("/reports/upload")
async def upload_lab_report():
    """Upload completed lab report"""
    return {"message": "Upload successful", "report_id": "LAB999"}
 
 
@router.post("/reports/verify")
async def verify_critical_value():
    """Verify critical value before release"""
    return {"message": "Value verified and released"}
 