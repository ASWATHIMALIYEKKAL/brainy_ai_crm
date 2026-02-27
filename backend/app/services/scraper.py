"""
BrainyWorks – Website Scraper Service
Extracts text content from URLs for Knowledge Base ingestion.
"""

import logging
import httpx
from bs4 import BeautifulSoup
from typing import Optional

logger = logging.getLogger(__name__)

async def scrape_url(url: str) -> Optional[str]:
    """
    Fetch a URL and extract its main text content.
    Crips through HTML tags to find meaningful content.
    """
    try:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            response = await client.get(url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get text
            text = soup.get_text()
            
            # Break into lines and remove leading/trailing whitespace
            lines = (line.strip() for line in text.splitlines())
            # Break multi-headlines into a line each
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            # Drop blank lines
            text = "\n".join(chunk for chunk in chunks if chunk)
            
            return text
            
    except Exception as e:
        logger.error(f"Failed to scrape URL {url}: {e}")
        return None
