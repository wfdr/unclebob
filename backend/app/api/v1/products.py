"""Product API endpoints"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from app.db.database import get_db
from app.models import Product, ProductPrice
from app.schemas.product import ProductResponse, ProductDetailResponse, PriceTrendResponse
from app.ml.model_manager import ModelManager
from app.main import app

router = APIRouter()


def get_model_manager() -> ModelManager:
    """Get model manager from app state"""
    return app.state.model_manager


@router.get("/", response_model=List[ProductResponse])
async def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, le=100),
    industry_id: Optional[int] = None,
    category_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    """List products with optional filtering"""
    query = select(Product)

    if industry_id:
        query = query.where(Product.industry_id == industry_id)

    if category_id:
        query = query.where(Product.category_id == category_id)

    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    products = result.scalars().all()

    return products


@router.get("/{product_id}", response_model=ProductDetailResponse)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    model_manager: ModelManager = Depends(get_model_manager)
):
    """Get detailed product information"""
    result = await db.execute(
        select(Product).where(Product.id == product_id)
    )
    product = result.scalar_one_or_none()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Get price trends
    price_predictor = model_manager.get_price_predictor()
    price_result = await db.execute(
        select(ProductPrice)
        .where(ProductPrice.product_id == product_id)
        .order_by(ProductPrice.recorded_at.desc())
        .limit(30)
    )
    prices = price_result.scalars().all()

    # Analyze trends if we have historical data
    trends = None
    if prices:
        import pandas as pd
        price_df = pd.DataFrame([
            {'product_id': p.product_id, 'price': p.price, 'recorded_at': p.recorded_at}
            for p in prices
        ])
        trends = price_predictor.get_price_trends(product_id, price_df)

    return {
        **product.__dict__,
        'price_trends': trends,
        'recent_prices': prices[:10]
    }


@router.get("/{product_id}/similar", response_model=List[ProductResponse])
async def get_similar_products(
    product_id: int,
    limit: int = Query(10, le=50),
    db: AsyncSession = Depends(get_db),
    model_manager: ModelManager = Depends(get_model_manager)
):
    """Get similar products using content-based filtering"""
    # Verify product exists
    result = await db.execute(
        select(Product).where(Product.id == product_id)
    )
    product = result.scalar_one_or_none()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Get recommendations from recommender system
    recommender = model_manager.get_recommender()
    recommendations = recommender.get_content_based_recommendations(
        product_id,
        n_recommendations=limit
    )

    if not recommendations:
        return []

    # Fetch recommended products
    product_ids = [rec[0] for rec in recommendations]
    result = await db.execute(
        select(Product).where(Product.id.in_(product_ids))
    )
    similar_products = result.scalars().all()

    return similar_products


@router.get("/{product_id}/price-forecast", response_model=PriceTrendResponse)
async def forecast_price(
    product_id: int,
    days: int = Query(30, ge=1, le=90),
    db: AsyncSession = Depends(get_db),
    model_manager: ModelManager = Depends(get_model_manager)
):
    """Forecast price trends for a product"""
    # Verify product exists
    result = await db.execute(
        select(Product).where(Product.id == product_id)
    )
    product = result.scalar_one_or_none()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Get historical prices
    price_result = await db.execute(
        select(ProductPrice)
        .where(ProductPrice.product_id == product_id)
        .order_by(ProductPrice.recorded_at)
    )
    prices = price_result.scalars().all()

    if len(prices) < 10:
        raise HTTPException(
            status_code=400,
            detail="Insufficient historical data for forecasting"
        )

    # Generate forecast
    price_predictor = model_manager.get_price_predictor()

    try:
        import pandas as pd
        price_df = pd.DataFrame([
            {'recorded_at': p.recorded_at, 'price': p.price}
            for p in prices
        ])

        # Train time series model if needed
        if not price_predictor.time_series_model:
            price_predictor.train_time_series_model(price_df)

        # Generate forecast
        forecast = price_predictor.forecast_price_trend(periods=days)

        return {
            'product_id': product_id,
            'forecast': forecast.to_dict('records'),
            'historical_average': price_df['price'].mean(),
            'current_price': prices[-1].price
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating forecast: {str(e)}"
        )
