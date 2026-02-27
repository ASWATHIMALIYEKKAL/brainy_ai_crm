"""
BrainyWorks – Agentic Orchestrator
Main engine that coordinates lead events, planning, and execution.
"""

import logging
from datetime import datetime
from typing import Dict, Any, Optional
from bson import ObjectId
from app.core.database import get_db
from app.services.orchestrator.state_analyzer import state_analyzer
from app.services.orchestrator.planner_agent import planner_agent
from app.services.orchestrator.tool_registry import tool_registry

logger = logging.getLogger(__name__)

class AgenticOrchestrator:
    def __init__(self):
        self.db = get_db()

    async def handle_event(self, event_type: str, lead_id: str, tenant_id: str, metadata: Dict[str, Any] = None):
        """
        Flow: Receive -> Analyze -> Plan -> Execute -> Log.
        """
        try:
            lead_oid = ObjectId(lead_id)
            metadata = metadata or {}
            
            # 1. Fetch Lead State & Analyze Stage
            state = await state_analyzer.get_state(lead_oid)
            if "error" in state:
                raise Exception(state["error"])
                
            # 2. Planner generates AI Action Plan
            plan = await planner_agent.generate_plan(event_type, state, metadata)
            
            # 3. Execute actions through Tool Registry
            results = []
            for action in plan.get("actions", []):
                action_type = action.get("type")
                params = action.get("params", {})
                
                await tool_registry.execute(action_type, params, lead_id, tenant_id)
                results.append({"action": action_type, "status": "executed"})
                
            # 4. Final Logging (Consolidated)
            await self.db.audit_logs.insert_one({
                "source": "Orchestrator",
                "event": event_type,
                "lead_id": lead_id,
                "timestamp": datetime.utcnow(),
                "plan": plan,
                "tenant_id": tenant_id
            })
            
            return {
                "status": "success",
                "goal": plan.get("goal"),
                "actions_triggered": len(results)
            }

        except Exception as e:
            logger.error(f"Orchestrator Error ({event_type}): {e}")
            return {"status": "error", "message": str(e)}

# Singleton instance
orchestrator = AgenticOrchestrator()
