"""
BrainyWorks – Sales Intelligence Prediction Engine
Uses historical data to predict churn, conversion, and engagement timing.
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, List
from app.services.ai.llm_provider import ai_provider

logger = logging.getLogger(__name__)

class PredictionEngine:
    async def predict_outcomes(self, lead_data: Dict[str, Any], history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Predict lead outcomes: conversion probability, churn risk.
        """
        prompt = f"""
        Analyze the lead's history and profile to predict sales outcomes.
        
        Lead Profile:
        {json.dumps(lead_data, indent=2)}
        
        Interaction History:
        {json.dumps(history, indent=2)}
        
        Return JSON:
        {{
            "conversion_probability": <float 0.0 to 1.0>,
            "churn_risk": <float 0.0 to 1.0>,
            "best_time_to_contact": "HH:MM format in UTC",
            "reasoning": "1-sentence explanation"
        }}
        """
        
        try:
            result_str = await ai_provider.generate(
                prompt=prompt,
                system_prompt="You are a data scientist specializing in sales forecasting.",
                temperature=0.1,
                json_mode=True
            )
            return json.loads(result_str.strip())
        except Exception as e:
            logger.error(f"Prediction engine error: {e}")
            return {
                "conversion_probability": 0.3,
                "churn_risk": 0.1,
                "best_time_to_contact": "14:00",
                "reasoning": "Automatic prediction failed."
            }

# Singleton instance
prediction_engine = PredictionEngine()
