from fastapi import Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.customer import CustomerService


def get_customer_service(db: Session = Depends(get_db)) -> CustomerService:
    """Get customer service dependency"""
    return CustomerService(db)