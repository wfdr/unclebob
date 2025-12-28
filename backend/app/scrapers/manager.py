"""Scraper manager for coordinating multiple scrapers"""

from typing import List, Dict, Any
import logging
import asyncio
from app.scrapers.insurance_scraper import InsuranceScraper
from app.scrapers.utilities_scraper import UtilitiesScraper

logger = logging.getLogger(__name__)


class ScraperManager:
    """Manages and coordinates multiple scrapers"""

    def __init__(self):
        self.scrapers = {
            'insurance': InsuranceScraper,
            'utilities': UtilitiesScraper,
            # Add more scrapers as they're implemented
        }

    async def scrape_industry(
        self,
        industry: str,
        category: str = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Scrape data for a specific industry

        Args:
            industry: Industry name (insurance, utilities, etc.)
            category: Specific category within industry
            **kwargs: Additional scraping parameters
        """
        scraper_class = self.scrapers.get(industry.lower())

        if not scraper_class:
            logger.warning(f"No scraper found for industry: {industry}")
            return []

        try:
            async with scraper_class() as scraper:
                products = await scraper.scrape_products(category, **kwargs)
                logger.info(f"Scraped {len(products)} products from {industry}")
                return products

        except Exception as e:
            logger.error(f"Error scraping {industry}: {str(e)}")
            return []

    async def scrape_multiple_industries(
        self,
        industries: List[str],
        **kwargs
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Scrape multiple industries concurrently

        Args:
            industries: List of industry names
            **kwargs: Additional scraping parameters
        """
        tasks = []
        for industry in industries:
            task = self.scrape_industry(industry, **kwargs)
            tasks.append(task)

        results = await asyncio.gather(*tasks, return_exceptions=True)

        return {
            industry: result if not isinstance(result, Exception) else []
            for industry, result in zip(industries, results)
        }

    async def get_product_details(
        self,
        industry: str,
        product_url: str
    ) -> Dict[str, Any]:
        """
        Get detailed information for a specific product

        Args:
            industry: Industry name
            product_url: Product URL to scrape
        """
        scraper_class = self.scrapers.get(industry.lower())

        if not scraper_class:
            logger.warning(f"No scraper found for industry: {industry}")
            return {}

        try:
            async with scraper_class() as scraper:
                details = await scraper.scrape_product_details(product_url)
                return details

        except Exception as e:
            logger.error(f"Error getting product details: {str(e)}")
            return {}

    def get_supported_industries(self) -> List[str]:
        """Get list of supported industries"""
        return list(self.scrapers.keys())
