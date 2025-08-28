from sqlalchemy.orm import Session
from typing import List, Optional
from app.repositories.customer import CustomerRepository
from app.schemas.customer import CustomerCreate, CustomerUpdate, CustomerResponse, CustomerListResponse
from app.models.customer import CustomerStatus
from app.utils.exceptions import CustomerNotFound, CustomerValidationError
import logging
import math

logger = logging.getLogger(__name__)


class CustomerService:
    def __init__(self, db: Session):
        self.repository = CustomerRepository(db)
    
    async def create_customer(self, customer_data: CustomerCreate) -> CustomerResponse:
        """Create a new customer with business logic validation"""
        # Add any business logic here (e.g., duplicate checks, validation rules)
        try:
            customer = await self.repository.create(customer_data)
            return CustomerResponse.from_orm(customer)
        except Exception as e:
            logger.error(f"Service: Failed to create customer: {e}")
            raise
    
    async def get_customer(self, customer_id: int) -> CustomerResponse:
        """Get customer by ID"""
        customer = await self.repository.get_by_id(customer_id)
        if not customer:
            raise CustomerNotFound(customer_id)
        return CustomerResponse.from_orm(customer)
    
    async def list_customers(
        self,
        page: int = 1,
        size: int = 20,
        status: Optional[CustomerStatus] = None,
        search: Optional[str] = None
    ) -> CustomerListResponse:
        """List customers with pagination and filtering"""
        if page < 1:
            raise CustomerValidationError("Page must be >= 1")
        if size < 1 or size > 100:
            raise CustomerValidationError("Size must be between 1 and 100")
        
        skip = (page - 1) * size
        customers, total = await self.repository.get_all(
            skip=skip, 
            limit=size, 
            status=status, 
            search=search
        )
        
        customer_responses = [CustomerResponse.from_orm(customer) for customer in customers]
        total_pages = math.ceil(total / size) if total > 0 else 1
        
        return CustomerListResponse(
            customers=customer_responses,
            total=total,
            page=page,
            size=size,
            pages=total_pages
        )
    
    async def update_customer(self, customer_id: int, customer_data: CustomerUpdate) -> CustomerResponse:
        """Update customer with business logic validation"""
        # Add any business logic here
        customer = await self.repository.update(customer_id, customer_data)
        return CustomerResponse.from_orm(customer)
    
    async def delete_customer(self, customer_id: int) -> bool:
        """Soft delete customer"""
        return await self.repository.delete(customer_id)
    
    async def permanently_delete_customer(self, customer_id: int) -> bool:
        """Permanently delete customer"""
        return await self.repository.hard_delete(customer_id)



