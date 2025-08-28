from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum,Identity
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class CustomerStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING = "pending"


# Identity(start=1001) tells Postgres to begin numbering from 1001.

# This works only on databases that support sequences/identity

class Customer(Base):
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True,server_default=Identity(start=1001))
    name = Column(String(255), nullable=False, index=True)
    address = Column(String(500), nullable=True)
    phone = Column(String(20), nullable=True, index=True)
    status = Column(
        SQLEnum(CustomerStatus), 
        nullable=False, 
        default=CustomerStatus.ACTIVE,
        index=True
    )
    
    # Audit fields
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<Customer(id={self.id}, name='{self.name}', status='{self.status}')>"