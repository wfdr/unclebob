"""Product and pricing models"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base


class Product(Base):
    """Product/Service model"""

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    description = Column(Text)
    category_id = Column(Integer, ForeignKey("categories.id"))
    industry_id = Column(Integer, ForeignKey("industries.id"))

    # Source information
    source_url = Column(String)
    source_name = Column(String)

    # Product details
    features = Column(JSON, default={})
    specifications = Column(JSON, default={})
    metadata = Column(JSON, default={})

    # Current price
    current_price = Column(Float)
    currency = Column(String, default="USD")

    # Ratings and reviews
    average_rating = Column(Float, default=0.0)
    review_count = Column(Integer, default=0)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_scraped_at = Column(DateTime(timezone=True))

    # Relationships
    category = relationship("Category", back_populates="products")
    industry = relationship("Industry", back_populates="products")
    prices = relationship("ProductPrice", back_populates="product")
    comparison_items = relationship("ComparisonItem", back_populates="product")

    def __repr__(self):
        return f"<Product {self.name}>"


class ProductPrice(Base):
    """Historical pricing data"""

    __tablename__ = "product_prices"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    price = Column(Float, nullable=False)
    currency = Column(String, default="USD")

    # Source of price
    source = Column(String)

    # Additional pricing info
    discount = Column(Float, default=0.0)
    promotion = Column(String)

    # Timestamp
    recorded_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship
    product = relationship("Product", back_populates="prices")

    def __repr__(self):
        return f"<ProductPrice product_id={self.product_id} price={self.price}>"
