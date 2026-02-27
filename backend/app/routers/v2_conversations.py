"""
BrainyWorks – Conversations Router (v2)
Exposes chat endpoint for the updated AI brain.
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.services.conversation.conversation_manager import conversation_manager

router = APIRouter()

class ChatRequest(BaseModel):
    conversation_id: str
    message: str

@router.post("/chat")
async def chat_with_ai(
    req: ChatRequest,
    current_user=Depends(get_current_user)
):
    """
    POST /api/v2/conversations/chat
    Primary endpoint for AI-driven conversation interaction.
    """
    result = await conversation_manager.handle_chat(
        conversation_id=req.conversation_id,
        user_message=req.message,
        tenant_id=current_user["tenant_id"]
    )
    
    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result["message"])
        
    return result
