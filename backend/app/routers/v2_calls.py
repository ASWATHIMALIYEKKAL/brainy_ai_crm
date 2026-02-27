"""
BrainyWorks – Calling Router (v2)
Exposes call analysis endpoint for the updated AI brain.
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.services.calling.calling_agent import calling_agent

router = APIRouter()

class AnalysisRequest(BaseModel):
    lead_id: str
    transcript: str

@router.post("/analyze")
async def analyze_call(
    req: AnalysisRequest,
    current_user=Depends(get_current_user)
):
    """
    POST /api/v2/calls/analyze
    Analyzes a call transcript and updates lead qualification metrics.
    """
    result = await calling_agent.process_transcript(
        lead_id=req.lead_id,
        transcript=req.transcript,
        tenant_id=current_user["tenant_id"]
    )
    
    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result["message"])
        
    return result

@router.get("/script/{lead_id}")
async def get_call_script(
    lead_id: str,
    current_user=Depends(get_current_user)
):
    """Get dynamic call script for a lead."""
    script = await calling_agent.get_script(lead_id)
    return {"script": script}
