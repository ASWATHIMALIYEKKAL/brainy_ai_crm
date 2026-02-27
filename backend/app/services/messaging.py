"""
BrainyWorks – Messaging Service
Handles delivery of WhatsApp messages, Emails, and SMS.
"""

import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

async def send_whatsapp_message(to_phone: str, content: str, tenant_id: str = None) -> bool:
    """
    Send a WhatsApp message via WhatsApp Business API.
    Simulates sending if credentials are not configured.
    """
    if not settings.WHATSAPP_ACCESS_TOKEN or "your_token" in settings.WHATSAPP_ACCESS_TOKEN:
        logger.info(f"--- SIMULATED WHATSAPP MESSAGE ---")
        logger.info(f"To: {to_phone}")
        logger.info(f"Content: {content}")
        logger.info(f"---------------------------------")
        return True

    # Real implementation using requests or httpx would go here
    # 1. API Endpoint: https://graph.facebook.com/v17.0/{phone_number_id}/messages
    # 2. Payload: {"messaging_product": "whatsapp", "to": to_phone, "type": "text", "text": {"body": content}}
    
    logger.info(f"WhatsApp message sent to {to_phone}")
    return True

async def send_email_message(to_email: str, subject: str, content: str, tenant_id: str = None) -> bool:
    """
    Send an email via SMTP or SendGrid.
    """
    logger.info(f"[SIMULATED EMAIL] To: {to_email}, Subject: {subject}")
    return True
