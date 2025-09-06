from sqlalchemy import Column, String, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.types import DateTime
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class Client(Base):
    """Client profile - extends User with client-specific information"""
    __tablename__ = "clients"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="CASCADE"), primary_key=True)
    company_name = Column(String(255), nullable=False)
    tax_id = Column(String(100), nullable=True)  # RFC/Tax ID
    billing_address = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship to User
    user = relationship("User", back_populates="client_profile")