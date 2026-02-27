"""
BrainyWorks – Agentic AI Orchestrator (State Machine Brain)
Routes leads to the correct agent based on their state and score.
This is the central nervous system of the sales automation pipeline.
"""

import logging
from datetime import datetime, timedelta
from bson import ObjectId
from app.ai import groq_client
from app.ai.agents import (
    qualification_agent,
    followup_agent,
    chatbot_agent,
    reporting_agent,
    insight_agent,
)

from app.ai import intelligence_service

logger = logging.getLogger(__name__)


async def process_new_lead(db, lead_id: str, tenant_id: str):
    """
    STATE: NEW_LEAD → Run QualificationAgent first.
    Based on score, route to Calling / Chatbot / Followup agent.
    1. Qualify lead via AI
    2. Update predictive analytics
    """
    logger.info(f"[Orchestrator] Processing new lead: {lead_id}")

    try:
        # Step 1: Qualify the lead
        score_result = await qualification_agent.qualify_lead(db, lead_id, tenant_id)
        score = score_result.get("score", 50)
        
        # Step 2: Predictive Intelligence
        await intelligence_service.update_conversion_probability(lead_id, tenant_id)

        # Step 3: Route based on score
        if score >= 70:
            logger.info(f"[Orchestrator] Hot lead ({score}) → Initiating Chatbot + Call Flag")
            await chatbot_agent.initiate_conversation(db, lead_id, tenant_id)
            await db.leads.update_one(
                {"_id": ObjectId(lead_id)},
                {"$set": {"flags.call_scheduled": True}}
            )
        elif score >= 40:
            logger.info(f"[Orchestrator] Warm lead ({score}) → Initiating Chatbot")
            await chatbot_agent.initiate_conversation(db, lead_id, tenant_id)
        else:
            logger.info(f"[Orchestrator] Cold lead ({score}) → Scheduling Follow-up sequence")
            await followup_agent.schedule_followup(db, lead_id, tenant_id, attempt=1)

        await _log_action(db, tenant_id, "qualification", lead_id, "process_new_lead",
                          {"score": score}, score_result)
        
    except Exception as e:
        logger.error(f"[Orchestrator Failure] Failed to process lead {lead_id}: {str(e)}")
        # Log failure as an action for visibility
        await _log_action(db, tenant_id, "orchestrator", lead_id, "error", 
                          {"error": str(e)}, {"status": "failed"})


async def process_no_reply_leads(db, tenant_id: str):
    """
    STATE: LEAD_NO_REPLY (>24h with no activity) → FollowupAgent.
    Runs periodically via scheduler.
    """
    cutoff = datetime.utcnow() - timedelta(hours=24)
    leads = await db.leads.find({
        "tenant_id": tenant_id,
        "status": {"$in": ["new", "contacted"]},
        "last_contacted": {"$lt": cutoff},
        "followup_attempts": {"$lt": 4},
    }).to_list(length=100)

    for lead in leads:
        lead_id = str(lead["_id"])
        attempt = lead.get("followup_attempts", 0) + 1
        logger.info(f"[Orchestrator] No-reply lead {lead_id}, attempt {attempt}")

        if attempt <= 3:
            await followup_agent.send_followup(db, lead_id, tenant_id, attempt)
        else:
            logger.info(f"[Orchestrator] Lead {lead_id} marked cold after {attempt} attempts")
            await db.leads.update_one(
                {"_id": ObjectId(lead_id)},
                {"$set": {"status": "lost", "flags.cold": True}}
            )


async def run_weekly_reporting(db, tenant_id: str):
    """
    STATE: WEEKLY_TRIGGER → ReportingAgent + InsightAgent.
    Creates AnalyticsSnapshot and generates AI business insights.
    """
    logger.info(f"[Orchestrator] Weekly reporting for tenant: {tenant_id}")
    snapshot = await reporting_agent.create_snapshot(db, tenant_id)
    insights = await insight_agent.generate_insights(db, tenant_id, snapshot)
    return {"snapshot": snapshot, "insights": insights}


async def _log_action(db, tenant_id, agent_type, lead_id, action, input_data, output_data):
    """Internal helper: log every agent action to AgentActions collection."""
    try:
        await db.agent_actions.insert_one({
            "tenant_id": tenant_id,
            "agent_type": agent_type,
            "lead_id": ObjectId(lead_id) if lead_id else None,
            "action": action,
            "input": input_data,
            "output": output_data,
            "status": "completed",
            "created_at": datetime.utcnow(),
        })
    except Exception as e:
        logger.error(f"Failed to log agent action: {e}")
