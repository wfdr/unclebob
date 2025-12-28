"""Centralized manager for all AI/ML models"""

import logging
from typing import Optional
from app.ml.nlp_processor import NLPProcessor
from app.ml.recommender import RecommenderSystem
from app.ml.price_predictor import PricePredictor
from app.ml.chatbot import AIChatbot
from app.ml.reinforcement_learning import RecommendationAgent
from app.core.config import settings

logger = logging.getLogger(__name__)


class ModelManager:
    """Centralized manager for all AI/ML models"""

    def __init__(self):
        """Initialize model manager"""
        self.nlp_processor: Optional[NLPProcessor] = None
        self.recommender: Optional[RecommenderSystem] = None
        self.price_predictor: Optional[PricePredictor] = None
        self.chatbot: Optional[AIChatbot] = None
        self.rl_agent: Optional[RecommendationAgent] = None

        self.initialized = False

    async def initialize(self):
        """Initialize all AI/ML models"""
        try:
            logger.info("Initializing AI/ML models...")

            # Initialize NLP processor
            logger.info("Loading NLP models...")
            self.nlp_processor = NLPProcessor()

            # Initialize recommender system
            logger.info("Initializing recommender system...")
            self.recommender = RecommenderSystem(model_path=settings.MODEL_PATH)
            self.recommender.load_model()  # Load if exists

            # Initialize price predictor
            logger.info("Initializing price predictor...")
            self.price_predictor = PricePredictor(model_path=settings.MODEL_PATH)
            self.price_predictor.load_models()  # Load if exists

            # Initialize chatbot
            if settings.OPENAI_API_KEY:
                logger.info("Initializing AI chatbot...")
                self.chatbot = AIChatbot()
            else:
                logger.warning("OpenAI API key not configured, chatbot disabled")

            # Initialize RL agent
            logger.info("Initializing reinforcement learning agent...")
            self.rl_agent = RecommendationAgent(
                n_products=10000,  # Will be updated dynamically
                model_path=settings.MODEL_PATH
            )
            self.rl_agent.load_model()  # Load if exists

            self.initialized = True
            logger.info("All AI/ML models initialized successfully")

        except Exception as e:
            logger.error(f"Error initializing models: {str(e)}")
            raise

    async def cleanup(self):
        """Cleanup and save models"""
        try:
            logger.info("Saving AI/ML models...")

            if self.recommender:
                self.recommender.save_model()

            if self.price_predictor:
                self.price_predictor.save_models()

            if self.rl_agent:
                self.rl_agent.save_model()

            logger.info("Models saved successfully")

        except Exception as e:
            logger.error(f"Error saving models: {str(e)}")

    def get_nlp_processor(self) -> NLPProcessor:
        """Get NLP processor instance"""
        if not self.nlp_processor:
            raise RuntimeError("NLP processor not initialized")
        return self.nlp_processor

    def get_recommender(self) -> RecommenderSystem:
        """Get recommender system instance"""
        if not self.recommender:
            raise RuntimeError("Recommender system not initialized")
        return self.recommender

    def get_price_predictor(self) -> PricePredictor:
        """Get price predictor instance"""
        if not self.price_predictor:
            raise RuntimeError("Price predictor not initialized")
        return self.price_predictor

    def get_chatbot(self) -> AIChatbot:
        """Get chatbot instance"""
        if not self.chatbot:
            raise RuntimeError("Chatbot not initialized or API key not configured")
        return self.chatbot

    def get_rl_agent(self) -> RecommendationAgent:
        """Get RL agent instance"""
        if not self.rl_agent:
            raise RuntimeError("RL agent not initialized")
        return self.rl_agent

    def is_ready(self) -> bool:
        """Check if all models are ready"""
        return self.initialized
