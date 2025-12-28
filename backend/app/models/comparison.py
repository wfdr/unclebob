"""Comparison models"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base


class Comparison(Base):
    """User comparison sessions"""

    __tablename__ = "comparisons"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String)
    industry_id = Column(Integer, ForeignKey("industries.id"))
    category_id = Column(Integer, ForeignKey("categories.id"))

    # Search criteria
    criteria = Column(JSON, default={})

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="comparisons")
    items = relationship("ComparisonItem", back_populates="comparison")

    def __repr__(self):
        return f"<Comparison {self.id} user={self.user_id}>"


class ComparisonItem(Base):
    """Individual items in a comparison"""

    __tablename__ = "comparison_items"

    id = Column(Integer, primary_key=True, index=True)
    comparison_id = Column(Integer, ForeignKey("comparisons.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)

    # Ranking
    rank = Column(Integer)
    score = Column(Integer, default=0)

    # Notes
    notes = Column(String)

    # Timestamp
    added_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    comparison = relationship("Comparison", back_populates="items")
    product = relationship("Product", back_populates="comparison_items")

    def __repr__(self):
        return f"<ComparisonItem comparison={self.comparison_id} product={self.product_id}>"
