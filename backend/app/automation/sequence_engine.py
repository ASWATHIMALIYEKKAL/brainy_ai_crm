"""
BrainyWorks – Sequence Engine
Handles multi-step drip campaigns and automated follow-up logic.
"""

import logging
import asyncio
from datetime import datetime, timedelta
from bson import ObjectId
from app.core.database import db
from app.ai import groq_client
from app.ai.agents import chatbot_agent, calling_agent
from app.core.config import settings

logger = logging.getLogger(__name__)

async def run_sequence_engine():
    """
    Background loop for executing multi-step campaign sequences.
    Runs every hour.
    """
    logger.info("Starting Sequence Engine...")
    while True:
        try:
            await process_active_sequences()
        except Exception as e:
            logger.error(f"Error in sequence engine: {e}")
        
        await asyncio.sleep(3600)  # Check every hour

async def process_active_sequences():
    """
    Finds leads currently in a sequence and executes the next step if due.
    """
    # 1. Find all active sequences (campaign runs)
    active_runs = await db.campaign_runs.find({"status": "active"}).to_list(length=100)

    for run in active_runs:
        campaign = await db.campaigns.find_one({"_id": run["campaign_id"]})
        if not campaign:
            continue
            
        steps = campaign.get("steps", [])
        if not steps:
            continue

        # 2. Process each lead in the run
        for lead_entry in run.get("leads_progress", []):
            lead_id = lead_entry["lead_id"]
            current_step_idx = lead_entry.get("current_step", -1)
            last_action_at = lead_entry.get("last_action_at", run["run_at"])
            
            next_step_idx = current_step_idx + 1
            if next_step_idx >= len(steps):
                continue # Sequence finished for this lead
                
            next_step = steps[next_step_idx]
            wait_hours = next_step.get("wait_hours", 24)
            
            # Check if wait time is over
            if datetime.utcnow() < last_action_at + timedelta(hours=wait_hours):
                continue
                
            # 3. Check conditions (e.g., IF lead has not responded)
            if next_step.get("condition") == "no_response":
                # Check message history since last_action_at
                last_msg = await db.messages.find_one(
                    {"lead_id": lead_id, "sender": "lead", "created_at": {"$gt": last_action_at}}
                )
                if last_msg:
                    logger.info(f"Lead {lead_id} responded. Skipping next sequence step.")
                    continue

            # 4. Execute Step Action
            try:
                action_type = next_step.get("action")
                if action_type == "send_ai_message":
                    # Generate a contextual message using Groq based on template
                    lead = await db.leads.find_one({"_id": lead_id})
                    msg_content = await groq_client.chat_complete(
                        messages=[{"role": "system", "content": "Generate a follow-up message based on this lead data."},
                                  {"role": "user", "content": f"Lead: {lead['name']}. Template: {next_step['template']}"}]
                    )
                    # For now just log/store. In real app, send via WhatsApp/Email.
                    await db.messages.insert_one({
                        "lead_id": lead_id,
                        "sender": "ai",
                        "content": msg_content,
                        "created_at": datetime.utcnow(),
                        "metadata": {"sequence_step": next_step_idx, "campaign_id": campaign["_id"]}
                    })
                    
                    # Actual delivery
                    from app.services.messaging import send_whatsapp_message
                    await send_whatsapp_message(lead.get("phone"), msg_content, campaign["tenant_id"])
                    
                elif action_type == "trigger_call":
                    await calling_agent.initiate_call(db, str(lead_id), str(campaign["tenant_id"]))

                # 5. Update lead progress
                await db.campaign_runs.update_one(
                    {"_id": run["_id"], "leads_progress.lead_id": lead_id},
                    {"$set": {
                        "leads_progress.$.current_step": next_step_idx,
                        "leads_progress.$.last_action_at": datetime.utcnow()
                    }}
                )
                
                logger.info(f"Executed sequence step {next_step_idx} for lead {lead_id} in campaign {campaign['_id']}")
                
            except Exception as e:
                logger.error(f"Step execution failed for lead {lead_id}: {e}")
