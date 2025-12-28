"""Recommender system using collaborative and content-based filtering"""

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
from scipy.sparse import csr_matrix
from typing import List, Dict, Any, Tuple
import logging
import pickle
import os

logger = logging.getLogger(__name__)


class RecommenderSystem:
    """Hybrid recommender system combining collaborative and content-based filtering"""

    def __init__(self, model_path: str = "models"):
        """Initialize recommender system"""
        self.model_path = model_path
        self.user_item_matrix = None
        self.product_features = None
        self.scaler = StandardScaler()
        self.product_similarity_matrix = None

    def train_collaborative_filtering(
        self,
        interactions: pd.DataFrame
    ) -> None:
        """
        Train collaborative filtering model

        Args:
            interactions: DataFrame with columns [user_id, product_id, rating/interaction_score]
        """
        try:
            # Create user-item matrix
            self.user_item_matrix = interactions.pivot_table(
                index='user_id',
                columns='product_id',
                values='score',
                fill_value=0
            )

            logger.info(f"Collaborative filtering trained with {len(self.user_item_matrix)} users")

        except Exception as e:
            logger.error(f"Error training collaborative filtering: {str(e)}")
            raise

    def train_content_based_filtering(
        self,
        products: pd.DataFrame,
        feature_columns: List[str]
    ) -> None:
        """
        Train content-based filtering model

        Args:
            products: DataFrame with product information
            feature_columns: List of columns to use as features
        """
        try:
            # Extract and normalize features
            self.product_features = products[['product_id'] + feature_columns].set_index('product_id')

            # Scale features
            scaled_features = self.scaler.fit_transform(
                self.product_features.select_dtypes(include=[np.number])
            )

            # Compute product similarity matrix
            self.product_similarity_matrix = cosine_similarity(scaled_features)

            logger.info(f"Content-based filtering trained with {len(self.product_features)} products")

        except Exception as e:
            logger.error(f"Error training content-based filtering: {str(e)}")
            raise

    def get_collaborative_recommendations(
        self,
        user_id: int,
        n_recommendations: int = 10,
        exclude_interacted: bool = True
    ) -> List[Tuple[int, float]]:
        """
        Get recommendations using collaborative filtering

        Args:
            user_id: User ID
            n_recommendations: Number of recommendations
            exclude_interacted: Whether to exclude already interacted products

        Returns:
            List of (product_id, score) tuples
        """
        if self.user_item_matrix is None:
            logger.warning("Collaborative filtering not trained")
            return []

        try:
            # Get user's ratings
            if user_id not in self.user_item_matrix.index:
                # Cold start: return popular items
                return self._get_popular_items(n_recommendations)

            user_ratings = self.user_item_matrix.loc[user_id]

            # Find similar users
            user_similarity = cosine_similarity(
                [user_ratings],
                self.user_item_matrix
            )[0]

            # Get weighted average of similar users' ratings
            similar_users_idx = np.argsort(user_similarity)[-11:-1]  # Top 10 similar users (excluding self)
            similar_users = self.user_item_matrix.iloc[similar_users_idx]
            weighted_ratings = (similar_users.T * user_similarity[similar_users_idx]).sum(axis=1)

            # Exclude already interacted items
            if exclude_interacted:
                interacted_mask = user_ratings > 0
                weighted_ratings[interacted_mask] = -np.inf

            # Get top recommendations
            top_indices = np.argsort(weighted_ratings)[-n_recommendations:][::-1]
            recommendations = [
                (self.user_item_matrix.columns[idx], weighted_ratings.iloc[idx])
                for idx in top_indices
            ]

            return recommendations

        except Exception as e:
            logger.error(f"Error getting collaborative recommendations: {str(e)}")
            return []

    def get_content_based_recommendations(
        self,
        product_id: int,
        n_recommendations: int = 10
    ) -> List[Tuple[int, float]]:
        """
        Get similar products using content-based filtering

        Args:
            product_id: Reference product ID
            n_recommendations: Number of recommendations

        Returns:
            List of (product_id, similarity_score) tuples
        """
        if self.product_similarity_matrix is None:
            logger.warning("Content-based filtering not trained")
            return []

        try:
            product_idx = self.product_features.index.get_loc(product_id)
            similarities = self.product_similarity_matrix[product_idx]

            # Get top similar products (excluding the product itself)
            similar_indices = np.argsort(similarities)[-n_recommendations-1:-1][::-1]
            recommendations = [
                (self.product_features.index[idx], similarities[idx])
                for idx in similar_indices
            ]

            return recommendations

        except Exception as e:
            logger.error(f"Error getting content-based recommendations: {str(e)}")
            return []

    def get_hybrid_recommendations(
        self,
        user_id: int,
        n_recommendations: int = 10,
        collab_weight: float = 0.6,
        content_weight: float = 0.4
    ) -> List[Tuple[int, float]]:
        """
        Get recommendations using hybrid approach

        Args:
            user_id: User ID
            n_recommendations: Number of recommendations
            collab_weight: Weight for collaborative filtering
            content_weight: Weight for content-based filtering

        Returns:
            List of (product_id, score) tuples
        """
        try:
            # Get collaborative recommendations
            collab_recs = self.get_collaborative_recommendations(
                user_id,
                n_recommendations * 3  # Get more to combine
            )

            if not collab_recs:
                return []

            # Get user's recent interactions to find similar products
            user_ratings = self.user_item_matrix.loc[user_id]
            recent_products = user_ratings[user_ratings > 0].index[-5:]  # Last 5 interactions

            # Aggregate content-based recommendations from recent products
            content_scores = {}
            for product_id in recent_products:
                content_recs = self.get_content_based_recommendations(
                    product_id,
                    n_recommendations
                )
                for rec_id, score in content_recs:
                    content_scores[rec_id] = content_scores.get(rec_id, 0) + score

            # Combine scores
            hybrid_scores = {}
            for product_id, collab_score in collab_recs:
                content_score = content_scores.get(product_id, 0)
                hybrid_score = (
                    collab_weight * collab_score +
                    content_weight * content_score
                )
                hybrid_scores[product_id] = hybrid_score

            # Sort and return top recommendations
            sorted_recs = sorted(
                hybrid_scores.items(),
                key=lambda x: x[1],
                reverse=True
            )[:n_recommendations]

            return sorted_recs

        except Exception as e:
            logger.error(f"Error getting hybrid recommendations: {str(e)}")
            return []

    def _get_popular_items(self, n: int) -> List[Tuple[int, float]]:
        """Get most popular items (fallback for cold start)"""
        if self.user_item_matrix is None:
            return []

        popularity = self.user_item_matrix.sum(axis=0)
        top_items = popularity.nlargest(n)
        return list(zip(top_items.index, top_items.values))

    def save_model(self, filename: str = "recommender_model.pkl"):
        """Save trained model"""
        model_file = os.path.join(self.model_path, filename)
        os.makedirs(self.model_path, exist_ok=True)

        model_data = {
            'user_item_matrix': self.user_item_matrix,
            'product_features': self.product_features,
            'scaler': self.scaler,
            'product_similarity_matrix': self.product_similarity_matrix
        }

        with open(model_file, 'wb') as f:
            pickle.dump(model_data, f)

        logger.info(f"Model saved to {model_file}")

    def load_model(self, filename: str = "recommender_model.pkl"):
        """Load trained model"""
        model_file = os.path.join(self.model_path, filename)

        if not os.path.exists(model_file):
            logger.warning(f"Model file not found: {model_file}")
            return False

        try:
            with open(model_file, 'rb') as f:
                model_data = pickle.load(f)

            self.user_item_matrix = model_data['user_item_matrix']
            self.product_features = model_data['product_features']
            self.scaler = model_data['scaler']
            self.product_similarity_matrix = model_data['product_similarity_matrix']

            logger.info(f"Model loaded from {model_file}")
            return True

        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            return False
