from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
from app.models.customer import CustomerStatus
import re


class CustomerBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Customer name")
    address: Optional[str] = Field(None, max_length=500, description="Customer address")
    phone: Optional[str] = Field(None, max_length=20, description="Customer phone number")
    status: CustomerStatus = Field(CustomerStatus.ACTIVE, description="Customer status")
    
    @validator('name')
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError('Name cannot be empty or whitespace only')
        return v.strip()
    
    @validator('phone')
    def validate_phone(cls, v):
        if v is not None:
            # Basic phone validation - adjust regex as needed
            phone_pattern = r'^[\+]?[1-9][\d]{0,15}$'
            if not re.match(phone_pattern, v.replace('-', '').replace(' ', '')):
                raise ValueError('Invalid phone number format')
        return v


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    address: Optional[str] = Field(None, max_length=500)
    phone: Optional[str] = Field(None, max_length=20)
    status: Optional[CustomerStatus] = None
    
    @validator('name')
    def validate_name(cls, v):
        if v is not None and (not v or not v.strip()):
            raise ValueError('Name cannot be empty or whitespace only')
        return v.strip() if v else v
    
    @validator('phone')
    def validate_phone(cls, v):
        if v is not None:
            phone_pattern = r'^[\+]?[1-9][\d]{0,15}$'
            if not re.match(phone_pattern, v.replace('-', '').replace(' ', '')):
                raise ValueError('Invalid phone number format')
        return v


class CustomerResponse(CustomerBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class CustomerListResponse(BaseModel):
    customers: list[CustomerResponse]
    total: int
    page: int
    size: int
    pages: int
