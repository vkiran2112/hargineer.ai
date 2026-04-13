"""
Doctor Persona API Endpoints
Simplified version for initial testing
"""
 
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum
 
router = APIRouter()
 
 
class ReportStatus(str, Enum):
    """Lab report status"""
    PENDING = "pending"
    COMPLETE = "complete"
    CRITICAL = "critical"
 
 
class TestValue(BaseModel):
    """Individual test value"""
    value: float
    unit: str
    normal: str
    critical: bool = False
 
 
class LabReport(BaseModel):
    """Lab report model"""
    id: str
    patient_id: str
    patient_name: str
    test_type: str
    status: ReportStatus
    uploaded_by: str
    timestamp: datetime
    values: Optional[Dict[str, TestValue]] = None
    notes: Optional[str] = None
    acknowledged: bool = False
    medication_flag: Optional[str] = None
 
 
@router.get("/reports", response_model=List[LabReport])
async def get_doctor_reports(
    status: Optional[ReportStatus] = None,
    patient_id: Optional[str] = None
):
    """
    Get all lab reports accessible to doctor persona.
    Returns mock data for testing.
    """
    # Mock data
    mock_reports = [
        LabReport(
            id="LAB001",
            patient_id="PT-2891",
            patient_name="Sarah Johnson",
            test_type="Complete Blood Count",
            status=ReportStatus.CRITICAL,
            uploaded_by="lab-tech-1",
            timestamp=datetime(2025, 1, 15, 8, 23, 0),
            values={
                "hemoglobin": TestValue(
                    value=6.2,
                    unit="g/dL",
                    normal="12-16",
                    critical=True
                )
            },
            notes="Sample quality: Good. Verified 2x due to critical hemoglobin.",
            acknowledged=False
        )
    ]
    
    # Apply filters
    if status:
        mock_reports = [r for r in mock_reports if r.status == status]
    if patient_id:
        mock_reports = [r for r in mock_reports if r.patient_id == patient_id]
    
    return mock_reports
 
 
@router.get("/reports/{report_id}", response_model=LabReport)
async def get_report_detail(report_id: str):
    """Get detailed view of a specific lab report"""
    raise HTTPException(status_code=404, detail="Report not found")
 