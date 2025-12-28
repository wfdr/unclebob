"""Web scraping and data collection modules"""

from app.scrapers.base import BaseScraper
from app.scrapers.manager import ScraperManager

__all__ = ["BaseScraper", "ScraperManager"]
