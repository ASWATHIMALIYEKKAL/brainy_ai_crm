"""
BrainyWorks – Orchestrator Router (v2)
Exposes endpint for triggering orchestral events.
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.services.orchestrator.orchestrator import orchestrator

router = APIRouter()

class EventRequest(BaseModel):
    event_type: str # lead_created | message_received | call_completed
    lead_id: str
    metadata: Optional[Dict[str, Any]] = {}

@router.post("/event")
async def trigger_event(
    req: EventRequest,
    current_user=Depends(get_current_user)
):
    """
    POST /api/v2/orchestrator/event
    Entry point for all event-based sales automation triggers.
    """
    result = await orchestrator.handle_event(
        event_type=req.event_type,
        lead_id=req.lead_id,
        tenant_id=current_user["tenant_id"],
        metadata=req.metadata
    )
    
    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result["message"])
        
    return result
