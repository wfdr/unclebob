"""Product schemas"""

from pydantic import BaseModel, ConfigDict
from typing import Optional, Dict, Any, List
from datetime import datetime


class ProductResponse(BaseModel):
    """Product response schema"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: Optional[str] = None
    category_id: Optional[int] = None
    industry_id: Optional[int] = None
    current_price: Optional[float] = None
    currency: str = "USD"
    average_rating: float = 0.0
    review_count: int = 0
    features: Dict[str, Any] = {}
    created_at: datetime
    updated_at: Optional[datetime] = None


class ProductDetailResponse(ProductResponse):
    """Detailed product response with additional info"""
    specifications: Dict[str, Any] = {}
    metadata: Dict[str, Any] = {}
    source_url: Optional[str] = None
    source_name: Optional[str] = None
    price_trends: Optional[Dict[str, Any]] = None
    recent_prices: List[Dict[str, Any]] = []


class PriceTrendResponse(BaseModel):
    """Price forecast response"""
    product_id: int
    forecast: List[Dict[str, Any]]
    historical_average: float
    current_price: float
