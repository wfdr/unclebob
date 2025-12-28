"""Comparison API endpoints"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.db.database import get_db
from app.models import Comparison, ComparisonItem, Product
from app.schemas.comparison import (
    ComparisonCreate,
    ComparisonResponse,
    ComparisonAnalysis
)
from app.ml.model_manager import ModelManager
from app.main import app

router = APIRouter()


def get_model_manager() -> ModelManager:
    """Get model manager from app state"""
    return app.state.model_manager


@router.post("/", response_model=ComparisonResponse)
async def create_comparison(
    comparison: ComparisonCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new product comparison"""
    # Create comparison
    new_comparison = Comparison(
        user_id=comparison.user_id,
        name=comparison.name,
        industry_id=comparison.industry_id,
        category_id=comparison.category_id,
        criteria=comparison.criteria or {}
    )
    db.add(new_comparison)
    await db.flush()

    # Add products to comparison
    for product_id in comparison.product_ids:
        item = ComparisonItem(
            comparison_id=new_comparison.id,
            product_id=product_id
        )
        db.add(item)

    await db.commit()
    await db.refresh(new_comparison)

    return new_comparison


@router.get("/{comparison_id}", response_model=ComparisonResponse)
async def get_comparison(
    comparison_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get comparison details"""
    result = await db.execute(
        select(Comparison).where(Comparison.id == comparison_id)
    )
    comparison = result.scalar_one_or_none()

    if not comparison:
        raise HTTPException(status_code=404, detail="Comparison not found")

    return comparison


@router.get("/{comparison_id}/analyze", response_model=ComparisonAnalysis)
async def analyze_comparison(
    comparison_id: int,
    db: AsyncSession = Depends(get_db),
    model_manager: ModelManager = Depends(get_model_manager)
):
    """Get AI-powered analysis of comparison"""
    # Get comparison with items
    result = await db.execute(
        select(Comparison).where(Comparison.id == comparison_id)
    )
    comparison = result.scalar_one_or_none()

    if not comparison:
        raise HTTPException(status_code=404, detail="Comparison not found")

    # Get products in comparison
    items_result = await db.execute(
        select(ComparisonItem, Product)
        .join(Product)
        .where(ComparisonItem.comparison_id == comparison_id)
    )
    items = items_result.all()

    if len(items) < 2:
        raise HTTPException(
            status_code=400,
            detail="Comparison must have at least 2 products"
        )

    # Use chatbot to generate comparison analysis
    chatbot = model_manager.get_chatbot()

    products_data = [
        {
            'id': product.id,
            'name': product.name,
            'price': product.current_price,
            'description': product.description,
            'rating': product.average_rating,
            'features': product.features
        }
        for _, product in items
    ]

    # Generate pairwise comparisons for first two products
    if len(products_data) >= 2:
        explanation = await chatbot.explain_comparison(
            products_data[0],
            products_data[1]
        )
    else:
        explanation = "Comparison analysis unavailable."

    return {
        'comparison_id': comparison_id,
        'products': products_data,
        'analysis': explanation,
        'summary': f"Comparing {len(products_data)} products"
    }
