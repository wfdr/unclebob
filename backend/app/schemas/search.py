"""Search schemas"""

from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class SearchResponse(BaseModel):
    """Search result schema"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: Optional[str] = None
    current_price: Optional[float] = None
    average_rating: float = 0.0
    relevance_score: float = 0.0
