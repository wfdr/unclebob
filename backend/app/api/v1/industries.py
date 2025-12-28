"""Industry and category API endpoints"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.db.database import get_db
from app.models import Industry, Category
from app.schemas.industry import IndustryResponse, CategoryResponse

router = APIRouter()


@router.get("/", response_model=List[IndustryResponse])
async def list_industries(
    db: AsyncSession = Depends(get_db)
):
    """List all industries"""
    result = await db.execute(select(Industry))
    industries = result.scalars().all()
    return industries


@router.get("/{industry_id}/categories", response_model=List[CategoryResponse])
async def list_categories(
    industry_id: int,
    db: AsyncSession = Depends(get_db)
):
    """List categories for an industry"""
    result = await db.execute(
        select(Category).where(Category.industry_id == industry_id)
    )
    categories = result.scalars().all()
    return categories
