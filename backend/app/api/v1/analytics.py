"""Analytics API endpoints"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.db.database import get_db
from app.models import Product, ProductPrice, UserFeedback
from app.schemas.analytics import AnalyticsResponse
from datetime import datetime, timedelta

router = APIRouter()


@router.get("/overview", response_model=AnalyticsResponse)
async def get_analytics_overview(
    db: AsyncSession = Depends(get_db)
):
    """Get platform analytics overview"""
    # Total products
    product_count_result = await db.execute(
        select(func.count(Product.id))
    )
    total_products = product_count_result.scalar()

    # Average rating
    avg_rating_result = await db.execute(
        select(func.avg(Product.average_rating))
    )
    avg_rating = avg_rating_result.scalar() or 0

    # Recent activity (last 7 days)
    seven_days_ago = datetime.now() - timedelta(days=7)
    recent_prices_result = await db.execute(
        select(func.count(ProductPrice.id))
        .where(ProductPrice.recorded_at >= seven_days_ago)
    )
    recent_updates = recent_prices_result.scalar()

    # User feedback count
    feedback_count_result = await db.execute(
        select(func.count(UserFeedback.id))
    )
    total_feedback = feedback_count_result.scalar()

    return {
        'total_products': total_products,
        'average_rating': float(avg_rating),
        'recent_updates': recent_updates,
        'total_feedback': total_feedback,
        'timestamp': datetime.now()
    }
