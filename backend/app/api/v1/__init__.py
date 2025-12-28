"""API v1 router"""

from fastapi import APIRouter
from app.api.v1 import (
    products,
    recommendations,
    chatbot,
    search,
    comparisons,
    industries,
    analytics
)

api_router = APIRouter()

# Include sub-routers
api_router.include_router(products.router, prefix="/products", tags=["products"])
api_router.include_router(recommendations.router, prefix="/recommendations", tags=["recommendations"])
api_router.include_router(chatbot.router, prefix="/chat", tags=["chatbot"])
api_router.include_router(search.router, prefix="/search", tags=["search"])
api_router.include_router(comparisons.router, prefix="/comparisons", tags=["comparisons"])
api_router.include_router(industries.router, prefix="/industries", tags=["industries"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
