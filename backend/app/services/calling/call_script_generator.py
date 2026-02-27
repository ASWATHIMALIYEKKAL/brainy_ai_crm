"""
BrainyWorks – Call Script Generator
Generates personalized call scripts based on lead data and previous interactions.
"""

import logging
from typing import Dict, Any
from app.services.ai.llm_provider import ai_provider

logger = logging.getLogger(__name__)

class CallScriptGenerator:
    async def generate_script(self, lead_data: Dict[str, Any]) -> str:
        """
        Produce a dynamic, personalized sales script.
        """
        name = lead_data.get("name", "Potential Client")
        source = lead_data.get("source", "unknown")
        summary = lead_data.get("ai_summary", "a new lead interested in our services")
        
        prompt = f"""
        Generate a personalized sales call script.
        
        Lead Name: {name}
        Lead Source: {source}
        Sales Summary & Context: {summary}
        
        Script Sections:
        1. Opening/Introduction
        2. Connection/Rapport Building
        3. Value Proposition
        4. Discovery Questions
        5. Closing/Next Steps
        
        Output only the script text.
        """
        
        try:
            script = await ai_provider.generate(
                prompt=prompt,
                system_prompt="You are a senior sales consultant writing scripts for high-conversion outbound calls.",
                temperature=0.7
            )
            return script
        except Exception as e:
            logger.error(f"Failed to generate script: {e}")
            return f"Hello {name}, I'm calling from BrainyWorks about your interest in {source}..."

# Singleton instance
call_script_generator = CallScriptGenerator()
