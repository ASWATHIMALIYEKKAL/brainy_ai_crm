"""
BrainyWorks – AI Calling Agent Logic
Manages the lifecycle of an AI sales call logic.
"""

import logging
from datetime import datetime
from typing import Dict, Any, Optional
from bson import ObjectId
from app.core.database import get_db
from app.services.calling.call_script_generator import call_script_generator
from app.services.calling.transcript_analyzer import transcript_analyzer

logger = logging.getLogger(__name__)

class CallingAgent:
    def __init__(self):
        self.db = get_db()

    async def get_script(self, lead_id: str) -> str:
        """Fetch lead data and generate a script."""
        lead = await self.db.leads.find_one({"_id": ObjectId(lead_id)})
        if not lead:
            return "Error: Lead not found."
            
        return await call_script_generator.generate_script(lead)

    async def process_transcript(
        self, 
        lead_id: str, 
        transcript: str, 
        tenant_id: str
    ) -> Dict[str, Any]:
        """
        Analyzes transcript, updates lead score, and logs call.
        """
        try:
            lead_oid = ObjectId(lead_id)
            
            # 1. Analyze Transcript
            analysis = await transcript_analyzer.analyze_transcript(transcript)
            
            # 2. Save Transcript to CallLogs
            call_log = {
                "tenant_id": tenant_id,
                "lead_id": lead_oid,
                "timestamp": datetime.utcnow(),
                "transcript": transcript,
                "analysis": analysis,
                "sentiment": analysis.get("detected_sentiment"),
                "status": "completed"
            }
            await self.db.call_logs.insert_one(call_log)
            
            # 3. Update Lead Score
            score_adj = int(analysis.get("qualification_score", 0)) // 2
            await self.db.leads.update_one(
                {"_id": lead_oid},
                {
                    "$inc": {"score": score_adj},
                    "$set": {
                        "last_call_at": datetime.utcnow(),
                        "last_qualification_score": analysis.get("qualification_score")
                    }
                }
            )
            
            # 4. Log AI Action
            await self._log_action(
                agent="CallingAgent",
                lead_id=str(lead_id),
                action="call_analysis",
                status="success",
                metadata={"qualification_score": analysis.get("qualification_score")}
            )
            
            return {
                "status": "success",
                "analysis": analysis
            }

        except Exception as e:
            logger.error(f"Calling Agent Error: {e}")
            return {"status": "error", "message": str(e)}

    async def _log_action(self, agent: str, lead_id: str, action: str, status: str, metadata: dict):
        await self.db.agent_actions.insert_one({
            "agent": agent,
            "lead_id": lead_id,
            "action": action,
            "timestamp": datetime.utcnow(),
            "status": status,
            "metadata": metadata
        })

# Singleton instance
calling_agent = CallingAgent()
