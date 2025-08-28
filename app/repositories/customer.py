from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import and_, or_, func
from typing import List, Optional, Dict, Any
from app.models.customer import Customer, CustomerStatus
from app.schemas.customer import CustomerCreate, CustomerUpdate
from app.utils.exceptions import DatabaseError, CustomerNotFound
import logging

logger = logging.getLogger(__name__)


class CustomerRepository:
    def __init__(self, db: Session):
        self.db = db
    
    async def create(self, customer_data: CustomerCreate) -> Customer:
        """Create a new customer"""
        try:
            db_customer = Customer(**customer_data.dict())
            self.db.add(db_customer)
            self.db.commit()
            self.db.refresh(db_customer)
            logger.info(f"Created customer with id: {db_customer.id}")
            return db_customer
        except SQLAlchemyError as e:
            logger.error(f"Failed to create customer: {e}")
            self.db.rollback()
            raise DatabaseError("Failed to create customer")
    
    async def get_by_id(self, customer_id: int) -> Optional[Customer]:
        """Get customer by ID"""
        try:
            customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
            return customer
        except SQLAlchemyError as e:
            logger.error(f"Failed to get customer by id {customer_id}: {e}")
            raise DatabaseError("Failed to retrieve customer")
    
    async def get_all(
        self, 
        skip: int = 0, 
        limit: int = 20,
        status: Optional[CustomerStatus] = None,
        search: Optional[str] = None
    ) -> tuple[List[Customer], int]:
        """Get all customers with pagination and filtering"""
        try:
            query = self.db.query(Customer)
            
            # Apply filters
            if status:
                query = query.filter(Customer.status == status)
            
            if search:
                search_term = f"%{search}%"
                query = query.filter(
                    or_(
                        Customer.name.ilike(search_term),
                        Customer.phone.ilike(search_term),
                        Customer.address.ilike(search_term)
                    )
                )
            
            # Get total count for pagination
            total = query.count()
            
            # Apply pagination and ordering
            customers = query.order_by(Customer.created_at.desc()).offset(skip).limit(limit).all()
            
            return customers, total
        except SQLAlchemyError as e:
            logger.error(f"Failed to get customers: {e}")
            raise DatabaseError("Failed to retrieve customers")
    
    async def update(self, customer_id: int, customer_data: CustomerUpdate) -> Customer:
        """Update customer"""
        try:
            customer = await self.get_by_id(customer_id)
            if not customer:
                raise CustomerNotFound(customer_id)
            
            # Update only provided fields
            update_data = customer_data.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(customer, field, value)
            
            self.db.commit()
            self.db.refresh(customer)
            logger.info(f"Updated customer with id: {customer_id}")
            return customer
        except CustomerNotFound:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Failed to update customer {customer_id}: {e}")
            self.db.rollback()
            raise DatabaseError("Failed to update customer")
    
    async def delete(self, customer_id: int) -> bool:
        """Delete customer (soft delete by setting status to inactive)"""
        try:
            customer = await self.get_by_id(customer_id)
            if not customer:
                raise CustomerNotFound(customer_id)
            
            # Soft delete - just change status
            customer.status = CustomerStatus.INACTIVE
            self.db.commit()
            logger.info(f"Soft deleted customer with id: {customer_id}")
            return True
        except CustomerNotFound:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Failed to delete customer {customer_id}: {e}")
            self.db.rollback()
            raise DatabaseError("Failed to delete customer")
    
    async def hard_delete(self, customer_id: int) -> bool:
        """Permanently delete customer"""
        try:
            customer = await self.get_by_id(customer_id)
            if not customer:
                raise CustomerNotFound(customer_id)
            
            self.db.delete(customer)
            self.db.commit()
            logger.info(f"Hard deleted customer with id: {customer_id}")
            return True
        except CustomerNotFound:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Failed to hard delete customer {customer_id}: {e}")
            self.db.rollback()
            raise DatabaseError("Failed to delete customer")
