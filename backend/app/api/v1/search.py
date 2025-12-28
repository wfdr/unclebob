"""Search API endpoints"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from typing import List, Optional
from app.db.database import get_db
from app.models import Product
from app.schemas.search import SearchResponse
from app.ml.model_manager import ModelManager
from app.main import app

router = APIRouter()


def get_model_manager() -> ModelManager:
    """Get model manager from app state"""
    return app.state.model_manager


@router.get("/", response_model=List[SearchResponse])
async def search_products(
    q: str = Query(..., min_length=2),
    industry_id: Optional[int] = None,
    category_id: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    limit: int = Query(20, le=100),
    db: AsyncSession = Depends(get_db),
    model_manager: ModelManager = Depends(get_model_manager)
):
    """Search products with AI-enhanced relevance"""
    # Build base query
    query = select(Product).where(
        or_(
            Product.name.ilike(f"%{q}%"),
            Product.description.ilike(f"%{q}%")
        )
    )

    # Apply filters
    if industry_id:
        query = query.where(Product.industry_id == industry_id)

    if category_id:
        query = query.where(Product.category_id == category_id)

    if min_price is not None:
        query = query.where(Product.current_price >= min_price)

    if max_price is not None:
        query = query.where(Product.current_price <= max_price)

    query = query.limit(limit * 2)  # Get more for reranking

    # Execute query
    result = await db.execute(query)
    products = result.scalars().all()

    if not products:
        return []

    # Use NLP to rerank results by relevance
    nlp_processor = model_manager.get_nlp_processor()

    # Generate embedding for search query
    query_embedding = nlp_processor.get_embeddings([q])[0]

    # Calculate relevance scores
    scored_products = []
    for product in products:
        # Generate embedding for product
        product_text = f"{product.name} {product.description}"
        product_embedding = nlp_processor.get_embeddings([product_text])[0]

        # Calculate similarity
        import numpy as np
        similarity = np.dot(query_embedding, product_embedding) / (
            np.linalg.norm(query_embedding) * np.linalg.norm(product_embedding)
        )

        scored_products.append({
            'product': product,
            'relevance_score': float(similarity)
        })

    # Sort by relevance
    scored_products.sort(key=lambda x: x['relevance_score'], reverse=True)

    # Return top results
    return [
        {
            **item['product'].__dict__,
            'relevance_score': item['relevance_score']
        }
        for item in scored_products[:limit]
    ]
