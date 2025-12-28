"""Analytics schemas"""

from pydantic import BaseModel
from datetime import datetime


class AnalyticsResponse(BaseModel):
    """Analytics overview response"""
    total_products: int
    average_rating: float
    recent_updates: int
    total_feedback: int
    timestamp: datetime
