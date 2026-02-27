"""
BrainyWorks – Lead State Analyzer
Determines the current stage and engagement level of a lead.
"""

import logging
from typing import Dict, Any
from app.core.database import get_db

logger = logging.getLogger(__name__)

class StateAnalyzer:
    def __init__(self):
        self.db = get_db()

    async def get_state(self, lead_id: Any) -> Dict[str, Any]:
        """
        Analyze lead data to provide context for the planner.
        """
        lead = await self.db.leads.find_one({"_id": lead_id})
        if not lead:
            return {"error": "Lead not found"}
            
        stage = lead.get("status", "New")
        score = lead.get("score", 0)
        
        engagement = "High" if score > 70 else "Medium" if score > 30 else "Low"
        
        return {
            "lead_id": str(lead_id),
            "current_stage": stage,
            "lead_score": score,
            "engagement_level": engagement,
            "ai_summary": lead.get("ai_summary", ""),
            "last_contact": lead.get("last_contact_at")
        }

# Singleton instance
state_analyzer = StateAnalyzer()
