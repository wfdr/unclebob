"""Recommendation schemas"""

from pydantic import BaseModel
from typing import Optional


class RecommendationResponse(BaseModel):
    """Recommendation response schema"""
    id: int
    name: str
    description: Optional[str] = None
    current_price: Optional[float] = None
    average_rating: float = 0.0
    score: float
    method: str


class FeedbackRequest(BaseModel):
    """User feedback request schema"""
    user_id: int
    product_id: int
    rating: Optional[float] = None
    comment: Optional[str] = None
    feedback_type: Optional[str] = None
    clicked: bool = False
    purchased: bool = False
