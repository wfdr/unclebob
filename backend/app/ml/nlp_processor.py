"""NLP processing for text analysis and categorization"""

import spacy
from transformers import pipeline, AutoTokenizer, AutoModel
from sentence_transformers import SentenceTransformer
import torch
from typing import List, Dict, Any, Tuple
import logging
import numpy as np

logger = logging.getLogger(__name__)


class NLPProcessor:
    """Natural Language Processing for text analysis"""

    def __init__(self):
        """Initialize NLP models"""
        try:
            # Load spaCy model for general NLP tasks
            self.nlp = spacy.load("en_core_web_sm")

            # Load sentence transformer for embeddings
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')

            # Load sentiment analysis pipeline
            self.sentiment_analyzer = pipeline(
                "sentiment-analysis",
                model="distilbert-base-uncased-finetuned-sst-2-english"
            )

            # Load zero-shot classification for categorization
            self.classifier = pipeline(
                "zero-shot-classification",
                model="facebook/bart-large-mnli"
            )

            logger.info("NLP models loaded successfully")

        except Exception as e:
            logger.error(f"Error loading NLP models: {str(e)}")
            raise

    def extract_entities(self, text: str) -> List[Dict[str, str]]:
        """
        Extract named entities from text

        Args:
            text: Input text

        Returns:
            List of entities with type and text
        """
        doc = self.nlp(text)
        entities = [
            {
                'text': ent.text,
                'label': ent.label_,
                'start': ent.start_char,
                'end': ent.end_char
            }
            for ent in doc.ents
        ]
        return entities

    def extract_keywords(self, text: str, top_n: int = 10) -> List[Tuple[str, float]]:
        """
        Extract keywords from text using statistical methods

        Args:
            text: Input text
            top_n: Number of top keywords to return

        Returns:
            List of (keyword, score) tuples
        """
        doc = self.nlp(text)

        # Filter for nouns, adjectives, and verbs
        keywords = {}
        for token in doc:
            if token.pos_ in ['NOUN', 'ADJ', 'VERB'] and not token.is_stop:
                lemma = token.lemma_.lower()
                keywords[lemma] = keywords.get(lemma, 0) + 1

        # Sort by frequency
        sorted_keywords = sorted(keywords.items(), key=lambda x: x[1], reverse=True)
        return sorted_keywords[:top_n]

    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """
        Analyze sentiment of text

        Args:
            text: Input text

        Returns:
            Sentiment label and score
        """
        try:
            result = self.sentiment_analyzer(text[:512])[0]  # Truncate to model max length
            return {
                'label': result['label'],
                'score': result['score']
            }
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {str(e)}")
            return {'label': 'NEUTRAL', 'score': 0.5}

    def categorize_text(
        self,
        text: str,
        candidate_labels: List[str],
        multi_label: bool = False
    ) -> Dict[str, Any]:
        """
        Categorize text into one or more categories

        Args:
            text: Input text
            candidate_labels: Possible categories
            multi_label: Whether to allow multiple categories

        Returns:
            Category predictions with scores
        """
        try:
            result = self.classifier(
                text[:512],
                candidate_labels,
                multi_label=multi_label
            )
            return {
                'labels': result['labels'],
                'scores': result['scores']
            }
        except Exception as e:
            logger.error(f"Error categorizing text: {str(e)}")
            return {'labels': [], 'scores': []}

    def get_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for texts

        Args:
            texts: List of input texts

        Returns:
            Numpy array of embeddings
        """
        try:
            embeddings = self.sentence_model.encode(texts)
            return embeddings
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            return np.array([])

    def compute_similarity(self, text1: str, text2: str) -> float:
        """
        Compute semantic similarity between two texts

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity score (0-1)
        """
        try:
            embeddings = self.get_embeddings([text1, text2])
            similarity = np.dot(embeddings[0], embeddings[1]) / (
                np.linalg.norm(embeddings[0]) * np.linalg.norm(embeddings[1])
            )
            return float(similarity)
        except Exception as e:
            logger.error(f"Error computing similarity: {str(e)}")
            return 0.0

    def summarize_text(self, text: str, max_length: int = 150) -> str:
        """
        Generate a summary of the text

        Args:
            text: Input text
            max_length: Maximum length of summary

        Returns:
            Summary text
        """
        doc = self.nlp(text)

        # Simple extractive summarization using first sentences
        sentences = [sent.text for sent in doc.sents]
        summary = ' '.join(sentences[:3])  # Take first 3 sentences

        if len(summary) > max_length:
            summary = summary[:max_length] + "..."

        return summary

    def process_product_description(self, description: str) -> Dict[str, Any]:
        """
        Comprehensive processing of product description

        Args:
            description: Product description text

        Returns:
            Processed information including entities, keywords, sentiment
        """
        return {
            'entities': self.extract_entities(description),
            'keywords': self.extract_keywords(description),
            'sentiment': self.analyze_sentiment(description),
            'summary': self.summarize_text(description),
            'embedding': self.get_embeddings([description])[0].tolist()
        }

    def categorize_product(
        self,
        product_name: str,
        description: str,
        industries: List[str]
    ) -> Dict[str, Any]:
        """
        Categorize a product into industry/category

        Args:
            product_name: Name of product
            product_description: Description of product
            industries: List of possible industries

        Returns:
            Categorization results
        """
        combined_text = f"{product_name}. {description}"

        industry_result = self.categorize_text(
            combined_text,
            industries,
            multi_label=False
        )

        return {
            'primary_industry': industry_result['labels'][0] if industry_result['labels'] else None,
            'confidence': industry_result['scores'][0] if industry_result['scores'] else 0.0,
            'all_predictions': dict(zip(industry_result['labels'], industry_result['scores']))
        }
