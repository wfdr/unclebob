"""User feedback and interaction models"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base


class UserFeedback(Base):
    """User feedback on recommendations"""

    __tablename__ = "user_feedbacks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)

    # Feedback details
    rating = Column(Float)
    comment = Column(Text)
    feedback_type = Column(String)  # helpful, not_helpful, inaccurate, etc.

    # Context
    context = Column(String)  # where the feedback was given

    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="feedbacks")

    def __repr__(self):
        return f"<UserFeedback user={self.user_id} product={self.product_id}>"


class UserInteraction(Base):
    """Track user interactions for reinforcement learning"""

    __tablename__ = "user_interactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"))

    # Interaction details
    interaction_type = Column(String)  # view, click, compare, save, etc.
    session_id = Column(String)

    # Duration (for view interactions)
    duration = Column(Integer)  # in seconds

    # Context
    source = Column(String)  # search, recommendation, comparison, etc.

    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="interactions")

    def __repr__(self):
        return f"<UserInteraction user={self.user_id} type={self.interaction_type}>"
