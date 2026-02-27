"""
BrainyWorks – Sales Intelligence Scoring Engine
Implements hybrid rule-based and AI-powered lead scoring.
"""

import json
import logging
from typing import Dict, Any
from app.services.ai.llm_provider import ai_provider

logger = logging.getLogger(__name__)

class ScoringEngine:
    async def calculate_score(self, lead_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate lead score using rules and LLM reasoning.
        """
        # 1. Rule-Based Base Score
        base_score = self._calculate_base_rules(lead_data)
        
        # 2. AI Enhancement
        prompt = f"""
        Evaluate this lead's conversion potential.
        
        Lead Data:
        {json.dumps(lead_data, indent=2)}
        Base Rule Score: {base_score}
        
        Return JSON:
        {{
            "ai_score_adjustment": <int -20 to 50>,
            "reasoning": "2-sentence justification",
            "hot_lead": boolean,
            "recommended_next_step": "string"
        }}
        """
        
        try:
            ai_data_str = await ai_provider.generate(
                prompt=prompt,
                system_prompt="You are a senior sales analyst specialized in lead qualification.",
                temperature=0.1,
                json_mode=True
            )
            ai_data = json.loads(ai_data_str.strip())
        except Exception as e:
            logger.error(f"AI scoring enhancement error: {e}")
            ai_data = {"ai_score_adjustment": 0, "reasoning": "AI analysis skipped.", "hot_lead": False, "recommended_next_step": "Generic follow-up"}

        final_score = min(100, max(0, base_score + ai_data.get("ai_score_adjustment", 0)))
        
        return {
            "score": final_score,
            "base_score": base_score,
            "ai_adjustment": ai_data.get("ai_score_adjustment"),
            "reasoning": ai_data.get("reasoning"),
            "is_hot": ai_data.get("hot_lead", False),
            "next_step": ai_data.get("recommended_next_step")
        }

    def _calculate_base_rules(self, lead: Dict[str, Any]) -> int:
        score = 20  # Starting base
        
        if lead.get("email") and "@gmail.com" not in lead.get("email"):
            score += 10 # Business email
            
        if lead.get("phone"):
            score += 5
            
        source = lead.get("source", "").lower()
        if source in ["referral", "direct_demo_request"]:
            score += 30
        elif source in ["ad"]:
            score += 10
            
        return score

# Singleton instance
scoring_engine = ScoringEngine()
