"""Reinforcement learning for continuous model improvement"""

import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple, Optional
import logging
from collections import deque
import pickle
import os

logger = logging.getLogger(__name__)


class RecommendationAgent:
    """
    Reinforcement learning agent for improving recommendations
    Uses a simple Q-learning approach with online updates
    """

    def __init__(
        self,
        n_products: int,
        learning_rate: float = 0.1,
        discount_factor: float = 0.9,
        epsilon: float = 0.1,
        model_path: str = "models"
    ):
        """
        Initialize RL agent

        Args:
            n_products: Number of products in the catalog
            learning_rate: Learning rate (alpha)
            discount_factor: Discount factor (gamma)
            epsilon: Exploration rate
            model_path: Path to save/load models
        """
        self.n_products = n_products
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.epsilon = epsilon
        self.model_path = model_path

        # Q-table: state-action values
        # States are represented by user context features
        # Actions are product recommendations
        self.q_table = {}

        # Experience replay buffer
        self.replay_buffer = deque(maxlen=10000)

        # Performance metrics
        self.metrics = {
            'total_rewards': 0,
            'episodes': 0,
            'average_reward': 0
        }

    def get_state_representation(
        self,
        user_context: Dict[str, Any]
    ) -> str:
        """
        Convert user context to state representation

        Args:
            user_context: User context including preferences, history, etc.

        Returns:
            State string
        """
        # Simple state representation based on user preferences and recent actions
        features = []

        # Add user preference features
        if 'industry' in user_context:
            features.append(f"ind:{user_context['industry']}")

        if 'price_range' in user_context:
            features.append(f"pr:{user_context['price_range']}")

        if 'recent_category' in user_context:
            features.append(f"cat:{user_context['recent_category']}")

        # Create state string
        state = "|".join(sorted(features)) if features else "default"
        return state

    def choose_action(
        self,
        state: str,
        available_products: List[int],
        explore: bool = True
    ) -> int:
        """
        Choose product to recommend using epsilon-greedy policy

        Args:
            state: Current state
            available_products: List of available product IDs
            explore: Whether to use exploration

        Returns:
            Product ID to recommend
        """
        # Epsilon-greedy action selection
        if explore and np.random.random() < self.epsilon:
            # Explore: random action
            return np.random.choice(available_products)
        else:
            # Exploit: choose best known action
            if state not in self.q_table:
                self.q_table[state] = {}

            # Get Q-values for available products
            q_values = {
                product: self.q_table[state].get(product, 0.0)
                for product in available_products
            }

            # Choose product with highest Q-value
            best_product = max(q_values.items(), key=lambda x: x[1])[0]
            return best_product

    def update_q_value(
        self,
        state: str,
        action: int,
        reward: float,
        next_state: str,
        next_available_products: List[int]
    ):
        """
        Update Q-value using Q-learning update rule

        Args:
            state: Current state
            action: Action taken (product recommended)
            reward: Reward received
            next_state: Next state
            next_available_products: Products available in next state
        """
        # Initialize Q-tables if needed
        if state not in self.q_table:
            self.q_table[state] = {}
        if next_state not in self.q_table:
            self.q_table[next_state] = {}

        # Current Q-value
        current_q = self.q_table[state].get(action, 0.0)

        # Maximum Q-value for next state
        next_q_values = [
            self.q_table[next_state].get(product, 0.0)
            for product in next_available_products
        ]
        max_next_q = max(next_q_values) if next_q_values else 0.0

        # Q-learning update
        new_q = current_q + self.learning_rate * (
            reward + self.discount_factor * max_next_q - current_q
        )

        self.q_table[state][action] = new_q

    def record_interaction(
        self,
        user_context: Dict[str, Any],
        recommended_product: int,
        user_feedback: Dict[str, Any]
    ):
        """
        Record user interaction and update model

        Args:
            user_context: User context at time of recommendation
            recommended_product: Product that was recommended
            user_feedback: User's response (click, purchase, rating, etc.)
        """
        # Calculate reward based on user feedback
        reward = self._calculate_reward(user_feedback)

        # Get state representation
        state = self.get_state_representation(user_context)

        # Store in replay buffer
        experience = {
            'state': state,
            'action': recommended_product,
            'reward': reward,
            'user_context': user_context,
            'feedback': user_feedback
        }
        self.replay_buffer.append(experience)

        # Update metrics
        self.metrics['total_rewards'] += reward
        self.metrics['episodes'] += 1
        self.metrics['average_reward'] = (
            self.metrics['total_rewards'] / self.metrics['episodes']
        )

        logger.info(
            f"Recorded interaction - Product: {recommended_product}, "
            f"Reward: {reward:.2f}, Avg Reward: {self.metrics['average_reward']:.2f}"
        )

    def _calculate_reward(self, feedback: Dict[str, Any]) -> float:
        """
        Calculate reward from user feedback

        Args:
            feedback: User feedback dictionary

        Returns:
            Reward value
        """
        reward = 0.0

        # Different feedback types have different reward values
        if feedback.get('clicked'):
            reward += 0.5

        if feedback.get('added_to_comparison'):
            reward += 1.0

        if feedback.get('purchased'):
            reward += 5.0

        if feedback.get('rated'):
            rating = feedback.get('rating', 0)
            reward += (rating / 5.0) * 2.0  # Normalize rating to -2.0 to 2.0

        if feedback.get('duration_seconds', 0) > 30:
            reward += 0.3  # User spent time viewing

        # Negative feedback
        if feedback.get('dismissed'):
            reward -= 0.5

        if feedback.get('reported'):
            reward -= 2.0

        return reward

    def batch_update(self, batch_size: int = 32):
        """
        Perform batch update using experience replay

        Args:
            batch_size: Number of experiences to sample
        """
        if len(self.replay_buffer) < batch_size:
            return

        # Sample random batch
        indices = np.random.choice(
            len(self.replay_buffer),
            size=batch_size,
            replace=False
        )

        for idx in indices:
            experience = self.replay_buffer[idx]

            # For simplicity, we use the same state as next_state
            # In a more complex implementation, we would track state transitions
            self.update_q_value(
                state=experience['state'],
                action=experience['action'],
                reward=experience['reward'],
                next_state=experience['state'],
                next_available_products=[experience['action']]  # Simplified
            )

        logger.info(f"Performed batch update with {batch_size} experiences")

    def get_recommendations_with_scores(
        self,
        user_context: Dict[str, Any],
        available_products: List[int],
        top_n: int = 10
    ) -> List[Tuple[int, float]]:
        """
        Get top N recommendations with Q-value scores

        Args:
            user_context: User context
            available_products: Available product IDs
            top_n: Number of recommendations

        Returns:
            List of (product_id, score) tuples
        """
        state = self.get_state_representation(user_context)

        if state not in self.q_table:
            self.q_table[state] = {}

        # Get Q-values for all available products
        product_scores = [
            (product, self.q_table[state].get(product, 0.0))
            for product in available_products
        ]

        # Sort by Q-value and return top N
        product_scores.sort(key=lambda x: x[1], reverse=True)
        return product_scores[:top_n]

    def save_model(self, filename: str = "rl_agent.pkl"):
        """Save RL agent state"""
        model_file = os.path.join(self.model_path, filename)
        os.makedirs(self.model_path, exist_ok=True)

        agent_state = {
            'q_table': self.q_table,
            'metrics': self.metrics,
            'hyperparameters': {
                'learning_rate': self.learning_rate,
                'discount_factor': self.discount_factor,
                'epsilon': self.epsilon
            }
        }

        with open(model_file, 'wb') as f:
            pickle.dump(agent_state, f)

        logger.info(f"RL agent saved to {model_file}")

    def load_model(self, filename: str = "rl_agent.pkl") -> bool:
        """Load RL agent state"""
        model_file = os.path.join(self.model_path, filename)

        if not os.path.exists(model_file):
            logger.warning(f"Model file not found: {model_file}")
            return False

        try:
            with open(model_file, 'rb') as f:
                agent_state = pickle.load(f)

            self.q_table = agent_state['q_table']
            self.metrics = agent_state['metrics']

            logger.info(f"RL agent loaded from {model_file}")
            return True

        except Exception as e:
            logger.error(f"Error loading RL agent: {str(e)}")
            return False

    def get_metrics(self) -> Dict[str, Any]:
        """Get current performance metrics"""
        return {
            **self.metrics,
            'q_table_size': len(self.q_table),
            'total_experiences': len(self.replay_buffer)
        }
