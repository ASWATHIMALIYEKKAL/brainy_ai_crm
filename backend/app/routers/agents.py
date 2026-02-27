"""
BrainyWorks – Agent Router
API endpoints for triggering manual AI agent actions.
"""

from fastapi import APIRouter, HTTPException, Depends
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.ai.agents.qualification_agent import analyze_and_qualify

router = APIRouter()

@router.post("/qualify/{lead_id}")
async def trigger_qualification(
    lead_id: str,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Manually trigger lead qualification analysis.
    """
    result = await analyze_and_qualify(db, lead_id, current_user["tenant_id"])
    if not result:
        raise HTTPException(status_code=500, detail="Qualification analysis failed")
    
    return {"status": "success", "qualification": result}
