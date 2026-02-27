"""
BrainyWorks – Transcript Analyzer
Analyzes call transcripts for sentiment, objections, and lead qualification.
"""

import logging
from typing import Dict, Any
from app.services.ai.llm_provider import ai_provider

logger = logging.getLogger(__name__)

class TranscriptAnalyzer:
    async def analyze_transcript(self, transcript: str) -> Dict[str, Any]:
        """
        Analyzes a sales call transcript and returns structured data.
        """
        prompt = f"""
        Analyze this sales call transcript.
        
        Transcript:
        {transcript}
        
        Requirements:
        1. detected_sentiment: Enum (POSITIVE, NEUTRAL, NEGATIVE)
        2. major_objections: List of strings
        3. qualification_score: Integer (0-100)
        4. follow_up_needed: Boolean
        5. summary: 2-sentence summary
        
        Return in valid JSON format only.
        """
        
        try:
            analysis = await ai_provider.generate(
                prompt=prompt,
                system_prompt="You are a sales operations analyst extracting key metrics from call transcripts.",
                temperature=0.1,
                structured=True
            )
            return analysis
        except Exception as e:
            logger.error(f"Transcript Analysis Error: {e}")
            return {
                "detected_sentiment": "NEUTRAL",
                "major_objections": [],
                "qualification_score": 0,
                "follow_up_needed": True,
                "summary": "Analysis failed."
            }

# Singleton instance
transcript_analyzer = TranscriptAnalyzer()
