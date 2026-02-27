"""
BrainyWorks – AI Proposal Generator
Auto-generates sales proposals based on lead requirements.
"""
from app.ai import groq_client

async def generate_proposal(lead_name: str, requirements: str, deal_value: float) -> str:
    prompt = f"""Generate a professional sales proposal.
Lead: {lead_name}
Requirements: {requirements}
Proposed Value: ₹{deal_value}

Structure:
1. Executive Summary
2. Proposed Solution
3. Pricing & Value
4. Next Steps

Tone: Professional, persuasive, and helpful.
"""
    return await groq_client.chat_complete(
        messages=[{"role": "user", "content": prompt}],
        temperature=0.6,
        max_tokens=1000
    )
