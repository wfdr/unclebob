"""Base scraper class"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
import logging
import asyncio
from bs4 import BeautifulSoup
import httpx
from app.core.config import settings

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """Base class for all scrapers"""

    def __init__(self):
        self.session = None
        self.headers = {
            'User-Agent': settings.USER_AGENT,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }

    async def __aenter__(self):
        """Async context manager entry"""
        self.session = httpx.AsyncClient(headers=self.headers, timeout=30.0)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.aclose()

    async def fetch(self, url: str) -> str:
        """Fetch HTML content from URL"""
        try:
            await asyncio.sleep(settings.SCRAPING_DELAY)
            response = await self.session.get(url)
            response.raise_for_status()
            return response.text
        except Exception as e:
            logger.error(f"Error fetching {url}: {str(e)}")
            raise

    def parse_html(self, html: str) -> BeautifulSoup:
        """Parse HTML content"""
        return BeautifulSoup(html, 'html.parser')

    @abstractmethod
    async def scrape_products(self, category: str, **kwargs) -> List[Dict[str, Any]]:
        """Scrape products from source - must be implemented by subclasses"""
        pass

    @abstractmethod
    async def scrape_product_details(self, product_url: str) -> Dict[str, Any]:
        """Scrape detailed product information - must be implemented by subclasses"""
        pass

    def extract_price(self, text: str) -> float:
        """Extract price from text"""
        import re
        # Remove currency symbols and commas
        cleaned = re.sub(r'[^\d.]', '', text)
        try:
            return float(cleaned)
        except ValueError:
            return 0.0

    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        return ' '.join(text.split()).strip()
