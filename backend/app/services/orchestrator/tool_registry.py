"""
BrainyWorks – Tool Registry
Executable actions that the Orchestrator can perform.
"""

import logging
from datetime import datetime
from typing import Dict, Any, List
from bson import ObjectId
from app.core.database import get_db

logger = logging.getLogger(__name__)

class ToolRegistry:
    def __init__(self):
        self.db = get_db()

    async def execute(self, action_type: str, params: Dict[str, Any], lead_id: str, tenant_id: str):
        """
        Executes a specific tool action.
        """
        try:
            lead_oid = ObjectId(lead_id)
            
            if action_type == "update_status":
                new_status = params.get("status")
                if new_status:
                    await self.db.leads.update_one(
                        {"_id": lead_oid},
                        {"$set": {"status": new_status, "updated_at": datetime.utcnow()}}
                    )
                    
            elif action_type == "send_whatsapp":
                # Implementation would call WhatsApp API
                logger.info(f"MOCK: Sending WhatsApp to {lead_id}: {params.get('text')}")
                
            elif action_type == "send_email":
                # Implementation would call Email API
                logger.info(f"MOCK: Sending Email to {lead_id}")

            elif action_type == "set_reminder":
                # Logic to add a reminder to a tasks collection
                logger.info(f"MOCK: Setting reminder for lead {lead_id}")

            # Log execution in AgentActions (Step logic requirement)
            await self.db.agent_actions.insert_one({
                "agent": "OrchestratorTool",
                "lead_id": lead_id,
                "action": action_type,
                "timestamp": datetime.utcnow(),
                "status": "success",
                "metadata": params
            })

        except Exception as e:
            logger.error(f"Tool Execution error ({action_type}): {e}")
            await self.db.agent_actions.insert_one({
                "agent": "OrchestratorTool",
                "lead_id": lead_id,
                "action": action_type,
                "timestamp": datetime.utcnow(),
                "status": "failed",
                "error": str(e)
            })

# Singleton instance
tool_registry = ToolRegistry()
