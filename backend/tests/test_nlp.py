"""NLP processor tests"""

import pytest
from app.ml.nlp_processor import NLPProcessor


@pytest.fixture
def nlp_processor():
    """Create NLP processor instance"""
    return NLPProcessor()


def test_extract_entities(nlp_processor):
    """Test entity extraction"""
    text = "Apple Inc. is located in Cupertino, California."
    entities = nlp_processor.extract_entities(text)
    assert len(entities) > 0
    assert any(e['label'] in ['ORG', 'GPE'] for e in entities)


def test_sentiment_analysis(nlp_processor):
    """Test sentiment analysis"""
    positive_text = "This product is amazing and works perfectly!"
    sentiment = nlp_processor.analyze_sentiment(positive_text)
    assert sentiment['label'] in ['POSITIVE', 'NEGATIVE']
    assert 0 <= sentiment['score'] <= 1


def test_get_embeddings(nlp_processor):
    """Test text embeddings"""
    texts = ["Hello world", "Test embedding"]
    embeddings = nlp_processor.get_embeddings(texts)
    assert embeddings.shape[0] == 2
    assert embeddings.shape[1] > 0


def test_compute_similarity(nlp_processor):
    """Test similarity computation"""
    text1 = "Car insurance for new drivers"
    text2 = "Auto insurance for young people"
    similarity = nlp_processor.compute_similarity(text1, text2)
    assert 0 <= similarity <= 1
    assert similarity > 0.5  # These should be fairly similar
