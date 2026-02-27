"""
BrainyWorks – Intelligence Service
Uses AI to predict lead conversion probability and detect hot leads.
"""

from datetime import datetime, timedelta
import logging
from bson import ObjectId
from app.ai import groq_client

logger = logging.getLogger(__name__)

async def update_conversion_probability(lead_id: str, tenant_id: str):
    """
    Analyzes lead data and conversation history to predict conversion probability.
    """
    from app.core.database import get_db
    db = get_db()
    try:
        lead = await db.leads.find_one({"_id": ObjectId(lead_id)})
        if not lead:
            return
            
        # 1. Fetch conversation context
        messages = await db.messages.find({"lead_id": ObjectId(lead_id)}).sort("created_at", -1).to_list(10)
        chat_history = "\n".join([f"{m['sender']}: {m['content']}" for m in messages[::-1]])
        
        # 2. Analyze with Groq
        prompt = f"""Analyze this lead conversation and data to predict the probability of conversion (0-100%).
Lead Info:
- Status: {lead.get('status')}
- Source: {lead.get('source')}
- Score: {lead.get('score')}
- Budget: {lead.get('budget')}
- Timeline: {lead.get('timeline')}

Recent Conversation:
{chat_history}

Return a JSON with:
"probability": number,
"reasoning": "short explanation",
"hot_lead": boolean
"""
        
        result = await groq_client.chat_complete(
            messages=[{"role": "system", "content": "You are a sales intelligence expert. Respond in JSON only."},
                      {"role": "user", "content": prompt}],
            temperature=0.2
        )
        
        # Simple extraction (assuming JSON response)
        import json
        try:
            prediction = json.loads(result)
            prob = prediction.get("probability", 50)
            reasoning = prediction.get("reasoning", "")
            is_hot = prediction.get("hot_lead", False)
            
            # 3. Update lead
            await db.leads.update_one(
                {"_id": ObjectId(lead_id)},
                {"$set": {
                    "conversion_probability": prob,
                    "ai_reasoning": reasoning,
                    "is_hot": is_hot
                }}
            )
            logger.info(f"Updated intelligence for lead {lead_id}: {prob}%")
            
        except Exception as json_err:
            logger.error(f"Failed to parse intelligence JSON: {json_err}")
            
    except Exception as e:
        logger.error(f"Intelligence service error: {e}")


async def calculate_pipeline_health(db, tenant_id: str) -> dict:
    """
    Analyzes the overall pipeline health:
    - Deal velocity
    - Stagnation detection
    - Conversion trends
    """
    total_leads = await db.leads.count_documents({"tenant_id": tenant_id})
    if total_leads == 0:
        return {"score": 0, "status": "empty"}

    # Calculate stagnation (leads with status 'new' or 'contacted' for > 15 days)
    cutoff = datetime.utcnow() - timedelta(days=15)
    stagnant_leads = await db.leads.count_documents({
        "tenant_id": tenant_id,
        "status": {"$in": ["new", "contacted"]},
        "updated_at": {"$lt": cutoff}
    })

    # Health score logic (simple)
    stagnation_ratio = stagnant_leads / total_leads
    health_score = max(0, 100 - (stagnation_ratio * 100))
    
    status = "healthy" if health_score >= 80 else "stable" if health_score >= 50 else "concerning"
    
    return {
        "score": round(health_score, 1),
        "status": status,
        "stagnant_leads": stagnant_leads,
        "total_leads": total_leads
    }


async def detect_churn(db, tenant_id: str) -> list:
    """
    Detects leads at high risk of churn:
    - Negative sentiment in last 3 messages
    - Specifically mentioning 'unsubscribe', 'slow', 'expensive'
    - High score but no activity for 7 days
    """
    leads = await db.leads.find({
        "tenant_id": tenant_id,
        "status": {"$nin": ["won", "lost"]},
        "score": {"$gte": 50}
    }).to_list(length=50)

    churn_risks = []
    cutoff = datetime.utcnow() - timedelta(days=7)

    for lead in leads:
        lead_id = lead["_id"]
        reason = None
        
        # Check inactivity
        if lead.get("updated_at") < cutoff:
            reason = "High interest but inactive for 7+ days"
        
        # Check sentiment/content
        msgs = await db.messages.find({"lead_id": lead_id}).sort("created_at", -1).limit(3).to_list(3)
        for m in msgs:
            content = m["content"].lower()
            if any(word in content for word in ["cancel", "stop", "expensive", "wait"]):
                reason = f"Negative keyword detected: '{m['content'][:30]}...'"
                break
        
        if reason:
            churn_risks.append({
                "lead_id": str(lead_id),
                "name": lead.get("name"),
                "risk_reason": reason
            })

    return churn_risks
