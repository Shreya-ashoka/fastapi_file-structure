from fastapi import APIRouter, Depends, Query, Path, status
from typing import Optional
from app.schemas.customer import (
    CustomerCreate, 
    CustomerUpdate, 
    CustomerResponse, 
    CustomerListResponse
)
from app.models.customer import CustomerStatus
from app.services.customer import CustomerService
from app.api.deps import get_customer_service

router = APIRouter()


@router.post(
    "/", 
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new customer",
    description="Create a new customer with the provided information"
)
async def create_customer(
    customer_data: CustomerCreate,
    service: CustomerService = Depends(get_customer_service)
):
    """Create a new customer"""
    return await service.create_customer(customer_data)


@router.get(
    "/",
    response_model=CustomerListResponse,
    summary="List all customers",
    description="Retrieve a paginated list of customers with optional filtering"
)
async def list_customers(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    status: Optional[CustomerStatus] = Query(None, description="Filter by status"),
    search: Optional[str] = Query(None, min_length=1, description="Search in name, phone, or address"),
    service: CustomerService = Depends(get_customer_service)
):
    """List customers with pagination and filtering"""
    return await service.list_customers(
        page=page,
        size=size,
        status=status,
        search=search
    )


@router.get(
    "/{customer_id}",
    response_model=CustomerResponse,
    summary="Get customer by ID",
    description="Retrieve a specific customer by their ID"
)
async def get_customer(
    customer_id: int = Path(..., gt=0, description="Customer ID"),
    service: CustomerService = Depends(get_customer_service)
):
    """Get customer by ID"""
    return await service.get_customer(customer_id)


@router.put(
    "/{customer_id}",
    response_model=CustomerResponse,
    summary="Update customer",
    description="Update an existing customer's information"
)
async def update_customer(
    customer_data: CustomerUpdate,
    customer_id: int = Path(..., gt=0, description="Customer ID"),
    service: CustomerService = Depends(get_customer_service)
):
    """Update customer"""
    return await service.update_customer(customer_id, customer_data)


@router.delete(
    "/{customer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Soft delete customer",
    description="Soft delete a customer (sets status to inactive)"
)
async def delete_customer(
    customer_id: int = Path(..., gt=0, description="Customer ID"),
    service: CustomerService = Depends(get_customer_service)
):
    """Soft delete customer"""
    await service.delete_customer(customer_id)


@router.delete(
    "/{customer_id}/permanent",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Permanently delete customer",
    description="Permanently delete a customer from the database"
)
async def permanently_delete_customer(
    customer_id: int = Path(..., gt=0, description="Customer ID"),
    service: CustomerService = Depends(get_customer_service)
):
    """Permanently delete customer"""
    await service.permanently_delete_customer(customer_id)
