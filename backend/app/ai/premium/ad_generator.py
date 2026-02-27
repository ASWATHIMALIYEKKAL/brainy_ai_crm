"""
BrainyWorks – AI Ad Copy Generator
Generates high-converting ad copy for Meta/Google Ads.
"""
from app.ai import groq_client

async def generate_ad_copy(product_name: str, target_audience: str, platform: str = "Meta") -> str:
    prompt = f"""Generate high-converting ad copy for {platform}.
Product: {product_name}
Audience: {target_audience}

Requirements:
- Hook the reader in the first line.
- Focus on benefits.
- Include a clear Call to Action (CTA).
- Max 200 words.
"""
    return await groq_client.chat_complete(
        messages=[{"role": "user", "content": prompt}],
        temperature=0.8
    )
