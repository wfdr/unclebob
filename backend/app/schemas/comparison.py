"""Comparison schemas"""

from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Dict, Any
from datetime import datetime


class ComparisonCreate(BaseModel):
    """Create comparison request schema"""
    user_id: int
    name: str
    industry_id: Optional[int] = None
    category_id: Optional[int] = None
    product_ids: List[int]
    criteria: Optional[Dict[str, Any]] = None


class ComparisonResponse(BaseModel):
    """Comparison response schema"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    name: str
    industry_id: Optional[int] = None
    category_id: Optional[int] = None
    created_at: datetime


class ComparisonAnalysis(BaseModel):
    """Comparison analysis response"""
    comparison_id: int
    products: List[Dict[str, Any]]
    analysis: str
    summary: str
