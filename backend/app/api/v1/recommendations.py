"""Recommendation API endpoints"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.db.database import get_db
from app.models import Product, User, UserInteraction, UserFeedback
from app.schemas.recommendation import RecommendationResponse, FeedbackRequest
from app.ml.model_manager import ModelManager
from app.main import app

router = APIRouter()


def get_model_manager() -> ModelManager:
    """Get model manager from app state"""
    return app.state.model_manager


@router.get("/for-user/{user_id}", response_model=List[RecommendationResponse])
async def get_user_recommendations(
    user_id: int,
    limit: int = Query(10, le=50),
    method: str = Query("hybrid", regex="^(collaborative|content|hybrid|rl)$"),
    db: AsyncSession = Depends(get_db),
    model_manager: ModelManager = Depends(get_model_manager)
):
    """Get personalized recommendations for a user"""
    # Verify user exists
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    recommendations = []

    if method == "rl":
        # Use reinforcement learning agent
        rl_agent = model_manager.get_rl_agent()

        # Get user context
        interaction_result = await db.execute(
            select(UserInteraction)
            .where(UserInteraction.user_id == user_id)
            .order_by(UserInteraction.created_at.desc())
            .limit(10)
        )
        recent_interactions = interaction_result.scalars().all()

        # Build user context
        user_context = {
            'user_id': user_id,
            'preferences': user.preferences,
            'recent_category': recent_interactions[0].product_id if recent_interactions else None
        }

        # Get all available products
        products_result = await db.execute(select(Product.id))
        available_products = [p for p, in products_result.all()]

        # Get RL recommendations
        rl_recs = rl_agent.get_recommendations_with_scores(
            user_context,
            available_products,
            top_n=limit
        )

        product_ids = [rec[0] for rec in rl_recs]
        scores = {rec[0]: rec[1] for rec in rl_recs}

    elif method == "hybrid":
        # Use hybrid recommender system
        recommender = model_manager.get_recommender()
        recs = recommender.get_hybrid_recommendations(user_id, n_recommendations=limit)

        product_ids = [rec[0] for rec in recs]
        scores = {rec[0]: rec[1] for rec in recs}

    elif method == "collaborative":
        recommender = model_manager.get_recommender()
        recs = recommender.get_collaborative_recommendations(user_id, n_recommendations=limit)

        product_ids = [rec[0] for rec in recs]
        scores = {rec[0]: rec[1] for rec in recs}

    else:  # content-based
        # Get user's recent liked products
        feedback_result = await db.execute(
            select(UserFeedback.product_id)
            .where(UserFeedback.user_id == user_id)
            .where(UserFeedback.rating >= 4.0)
            .order_by(UserFeedback.created_at.desc())
            .limit(1)
        )
        recent_product = feedback_result.scalar_one_or_none()

        if not recent_product:
            raise HTTPException(
                status_code=400,
                detail="No user history for content-based recommendations"
            )

        recommender = model_manager.get_recommender()
        recs = recommender.get_content_based_recommendations(
            recent_product,
            n_recommendations=limit
        )

        product_ids = [rec[0] for rec in recs]
        scores = {rec[0]: rec[1] for rec in recs}

    # Fetch product details
    if product_ids:
        products_result = await db.execute(
            select(Product).where(Product.id.in_(product_ids))
        )
        products = products_result.scalars().all()

        recommendations = [
            {
                **product.__dict__,
                'score': scores.get(product.id, 0),
                'method': method
            }
            for product in products
        ]

    return recommendations


@router.post("/feedback")
async def submit_feedback(
    feedback: FeedbackRequest,
    db: AsyncSession = Depends(get_db),
    model_manager: ModelManager = Depends(get_model_manager)
):
    """Submit user feedback on a recommendation"""
    # Record feedback in database
    user_feedback = UserFeedback(
        user_id=feedback.user_id,
        product_id=feedback.product_id,
        rating=feedback.rating,
        comment=feedback.comment,
        feedback_type=feedback.feedback_type
    )
    db.add(user_feedback)

    # Update RL agent with feedback
    rl_agent = model_manager.get_rl_agent()

    user_context = {
        'user_id': feedback.user_id,
        # Add more context as needed
    }

    feedback_dict = {
        'rated': True,
        'rating': feedback.rating,
        'clicked': feedback.clicked,
        'purchased': feedback.purchased
    }

    rl_agent.record_interaction(
        user_context=user_context,
        recommended_product=feedback.product_id,
        user_feedback=feedback_dict
    )

    await db.commit()

    return {"status": "success", "message": "Feedback recorded"}
