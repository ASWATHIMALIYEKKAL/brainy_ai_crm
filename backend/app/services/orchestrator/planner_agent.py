"""
BrainyWorks – Planner Agent
Generates structured JSON plans for lead engagement.
"""

import logging
from typing import Dict, Any, List
from app.services.ai.llm_provider import ai_provider

logger = logging.getLogger(__name__)

class PlannerAgent:
    async def generate_plan(self, event_type: str, state: Dict[str, Any], metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Uses AI to generate a structured JSON action plan.
        """
        prompt = f"""
        Objective: Generate a sales action plan for a {event_type} event.
        
        Lead Current State:
        {state}
        
        Event Metadata:
        {metadata}
        
        Generate a JSON plan with exactly these fields:
        {{
            "goal": "Brief description of the objective",
            "reasoning": "Why this action is chosen",
            "actions": [
                {{
                    "type": "send_whatsapp" | "send_email" | "update_status" | "set_reminder",
                    "params": {{}}
                }}
            ]
        }}
        
        Only return the JSON.
        """
        
        try:
            plan = await ai_provider.generate(
                prompt=prompt,
                system_prompt="You are a brilliant sales strategist. Plan the most effective next step to move the lead through the funnel.",
                temperature=0.3,
                structured=True
            )
            return plan
        except Exception as e:
            logger.error(f"Planner Agent Error: {e}")
            return {
                "goal": "Manual follow-up",
                "reasoning": "Strategy failed to generate.",
                "actions": [{"type": "update_status", "params": {"status": "Review Required"}}]
            }

# Singleton instance
planner_agent = PlannerAgent()
