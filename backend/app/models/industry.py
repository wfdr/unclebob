"""Industry and category models"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.db.database import Base


class Industry(Base):
    """Industry classification"""

    __tablename__ = "industries"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    slug = Column(String, unique=True, index=True, nullable=False)
    description = Column(Text)
    icon = Column(String)

    # Relationships
    categories = relationship("Category", back_populates="industry")
    products = relationship("Product", back_populates="industry")

    def __repr__(self):
        return f"<Industry {self.name}>"


class Category(Base):
    """Product/Service categories"""

    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    slug = Column(String, index=True, nullable=False)
    description = Column(Text)
    industry_id = Column(Integer, ForeignKey("industries.id"))

    # Relationships
    industry = relationship("Industry", back_populates="categories")
    products = relationship("Product", back_populates="category")

    def __repr__(self):
        return f"<Category {self.name}>"
