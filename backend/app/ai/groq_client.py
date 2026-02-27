"""
BrainyWorks – Groq LLM Client
Wraps the Groq API for chat completions, sentiment analysis, and tool calling.
"""

import json
import logging
from groq import AsyncGroq
from app.core.config import settings

logger = logging.getLogger(__name__)

# Single async Groq client instance
_client: AsyncGroq = None


def get_groq_client() -> AsyncGroq:
    """Return (and lazily initialize) the Groq async client."""
    global _client
    if _client is None:
        _client = AsyncGroq(api_key=settings.GROQ_API_KEY)
    return _client


async def chat_complete(
    messages: list,
    system_prompt: str = "",
    temperature: float = 0.7,
    max_tokens: int = 1024,
) -> str:
    """
    Send a chat completion request to Groq.
    Returns the assistant's text response.
    """
    client = get_groq_client()
    full_messages = []
    if system_prompt:
        full_messages.append({"role": "system", "content": system_prompt})
    full_messages.extend(messages)

    try:
        response = await client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=full_messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Groq API error: {e}")
        raise


async def analyze_sentiment(text: str) -> float:
    """
    Analyze sentiment of text. Returns float from -1.0 (negative) to 1.0 (positive).
    Uses few-shot JSON prompting for reliability.
    """
    prompt = f"""Analyze the sentiment of this text and respond ONLY with a JSON object.
Text: "{text}"
Respond: {{"score": <float between -1.0 and 1.0>, "label": "<positive|neutral|negative>"}}"""

    try:
        result = await chat_complete(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=64,
        )
        # Parse JSON from response
        data = json.loads(result.strip())
        return float(data.get("score", 0.0))
    except Exception as e:
        logger.error(f"Sentiment analysis error: {e}")
        return 0.0


async def score_lead(lead_data: dict) -> dict:
    """
    Use Groq to score a lead (0-100) based on their profile.
    Returns dict with score, conversion_probability, reasoning.
    """
    prompt = f"""You are a sales AI assistant. Score this lead from 0-100 based on their potential.

Lead Data:
- Name: {lead_data.get('name', 'Unknown')}
- Email: {lead_data.get('email', 'Not provided')}
- Phone: {lead_data.get('phone', 'Not provided')}
- Source: {lead_data.get('source', 'unknown')}
- Tags: {lead_data.get('tags', [])}
- Custom Fields: {lead_data.get('custom_fields', {})}

Respond ONLY with valid JSON:
{{
  "score": <0-100 integer>,
  "conversion_probability": <0.0-1.0 float>,
  "recommendation": "<qualify|nurture|followup|disqualify>",
  "reasoning": "<2-3 sentence explanation>",
  "best_channel": "<whatsapp|email|phone|chat>"
}}"""

    try:
        result = await chat_complete(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=256,
        )
        # Try to extract JSON even if extra text exists
        start = result.find("{")
        end = result.rfind("}") + 1
        json_str = result[start:end]
        return json.loads(json_str)
    except Exception as e:
        logger.error(f"Lead scoring error: {e}")
        return {
            "score": 50,
            "conversion_probability": 0.5,
            "recommendation": "nurture",
            "reasoning": "Could not analyze lead automatically.",
            "best_channel": "email",
        }


async def generate_insight(snapshot: dict) -> str:
    """
    Generate executive-level business insights from an analytics snapshot.
    """
    prompt = f"""You are a CRM analytics expert. Analyze these sales metrics and give 3 key actionable insights.

Metrics:
{json.dumps(snapshot, indent=2)}

Give bullet-point insights that a business owner can act on immediately. Be specific and concise."""

    return await chat_complete(
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5,
        max_tokens=512,
    )


async def generate_followup_message(lead: dict, attempt_number: int) -> str:
    """
    Generate a personalized follow-up message for a lead.
    """
    prompt = f"""You are a helpful sales assistant. Write a short, friendly follow-up message for this lead.

Lead Name: {lead.get('name', 'there')}
Attempt Number: {attempt_number}
Lead Source: {lead.get('source', 'unknown')}

Rules:
- Maximum 3 sentences
- Friendly and professional tone
- Include a clear call-to-action
- Don't be pushy or salesy
- If attempt > 2, make it a gentle final check-in

Write only the message, no extra text."""

    return await chat_complete(
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=150,
    )


async def extract_qualification_data(conversation_text: str) -> dict:
    """
    Analyze conversation text and extract lead qualification data.
    """
    prompt = f"""Analyze the following conversation and extract lead qualification details.
Respond ONLY with a valid JSON object.

Conversation:
{conversation_text}

JSON Format:
{{
  "budget": "<extracted budget or 'unknown'>",
  "timeline": "<extracted timeline or 'unknown'>",
  "requirement": "<primary needs/requirements or 'unknown'>",
  "interest_level": "<high|medium|low|unknown>",
  "intent": "<summary of lead's intent or 'unknown'>",
  "qualification_status": "<qualified|nurture|disqualified>",
  "score_adjustment": <integer between -20 and 50 to add/subtract from lead score>
}}"""

    try:
        result = await chat_complete(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=512,
        )
        # Try to extract JSON
        start = result.find("{")
        end = result.rfind("}") + 1
        return json.loads(result[start:end])
    except Exception as e:
        logger.error(f"Qualification extraction error: {e}")
        return {
            "budget": "unknown",
            "timeline": "unknown",
            "requirement": "unknown",
            "interest_level": "unknown",
            "intent": "unknown",
            "qualification_status": "nurture",
            "score_adjustment": 0
        }
