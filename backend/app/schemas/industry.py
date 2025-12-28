"""Industry and category schemas"""

from pydantic import BaseModel, ConfigDict
from typing import Optional


class IndustryResponse(BaseModel):
    """Industry response schema"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    description: Optional[str] = None
    icon: Optional[str] = None


class CategoryResponse(BaseModel):
    """Category response schema"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    description: Optional[str] = None
    industry_id: int
