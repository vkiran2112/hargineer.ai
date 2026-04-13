"""
Nurse Persona API Endpoints
Simplified version for initial testing
"""
 
from fastapi import APIRouter
 
router = APIRouter()
 
 
@router.get("/patients")
async def get_nurse_patients():
    """Get patients assigned to nurse's ward"""
    return {
        "patients": [
            {"id": "PT-2891", "name": "Sarah Johnson", "bed": "3A-12"},
            {"id": "PT-3102", "name": "Michael Chen", "bed": "3A-08"}
        ]
    }
 
 
@router.get("/medication-alerts")
async def get_medication_alerts():
    """Get medication safety alerts based on latest lab values"""
    return {
        "alerts": [
            {
                "patient_id": "PT-3102",
                "message": "Elevated creatinine - review nephrotoxic medications"
            }
        ]
    }
 
 
@router.get("/handover")
async def get_shift_handover():
    """Get compiled shift handover summary"""
    return {
        "shift": "Day Shift",
        "summary": "2 patients, 1 critical alert addressed, 1 medication hold"
    }
    