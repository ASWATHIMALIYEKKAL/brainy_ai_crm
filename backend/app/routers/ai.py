"""
BrainyWorks – AI Router
API endpoints for AI-driven interactions.
"""

from fastapi import APIRouter, HTTPException, Depends
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.ai.agents.chatbot_agent import generate_ai_reply

router = APIRouter()

@router.post("/reply/{conversation_id}")
async def trigger_ai_reply(
    conversation_id: str,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Manually trigger an AI reply for a conversation.
    """
    reply = await generate_ai_reply(db, conversation_id, current_user["tenant_id"])
    if not reply:
        raise HTTPException(status_code=500, detail="Failed to generate AI reply")
    
    return {"status": "success", "reply": reply}
@router.post("/premium/ad-copy")
async def get_ad_copy(req: dict, current_user=Depends(get_current_user)):
    """Generate AI Ad Copy."""
    from app.ai.premium.ad_generator import generate_ad_copy
    copy = await generate_ad_copy(
        req.get("product_name"), 
        req.get("target_audience"), 
        req.get("platform", "Meta")
    )
    return {"status": "success", "copy": copy}

@router.post("/premium/proposal")
async def get_proposal(req: dict, current_user=Depends(get_current_user)):
    """Generate AI Sales Proposal."""
    from app.ai.premium.proposal_generator import generate_proposal
    proposal = await generate_proposal(
        req.get("lead_name"), 
        req.get("requirements"), 
        req.get("deal_value", 0)
    )
    return {"status": "success", "proposal": proposal}
