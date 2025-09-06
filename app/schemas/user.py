from datetime import datetime
from typing import Optional, List
from uuid import UUID

from pydantic import BaseModel, EmailStr

from app.models.user import UserRoleEnum
from app.models.employee import EmployeePositionEnum


# Auth schemas
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# Base schemas
class UserBase(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str
    phone: Optional[str] = None
    is_active: bool = True


# Client-specific schemas
class ClientProfileBase(BaseModel):
    company_name: str
    tax_id: Optional[str] = None
    billing_address: Optional[str] = None


class ClientProfileCreate(ClientProfileBase):
    pass


class ClientProfileUpdate(BaseModel):
    company_name: Optional[str] = None
    tax_id: Optional[str] = None
    billing_address: Optional[str] = None


# Employee-specific schemas
class EmployeeProfileBase(BaseModel):
    employee_id: Optional[str] = None
    shift: Optional[str] = None
    position: EmployeePositionEnum


class EmployeeProfileCreate(EmployeeProfileBase):
    pass


class EmployeeProfileUpdate(BaseModel):
    employee_id: Optional[str] = None
    shift: Optional[str] = None
    position: Optional[EmployeePositionEnum] = None


# Admin-specific schemas (minimal for now)
class AdminProfileCreate(BaseModel):
    pass


class AdminProfileUpdate(BaseModel):
    pass


# Combined user creation schemas
class UserCreateClient(UserBase):
    password: str
    role: UserRoleEnum = UserRoleEnum.client
    client_profile: ClientProfileCreate


class UserCreateEmployee(UserBase):
    password: str
    role: UserRoleEnum = UserRoleEnum.employee
    employee_profile: EmployeeProfileCreate


class UserCreateAdmin(UserBase):
    password: str
    role: UserRoleEnum = UserRoleEnum.admin
    admin_profile: Optional[AdminProfileCreate] = None


# Update schemas
class UserUpdateClient(BaseModel):
    email: Optional[EmailStr] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None
    client_profile: Optional[ClientProfileUpdate] = None


class UserUpdateEmployee(BaseModel):
    email: Optional[EmailStr] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None
    employee_profile: Optional[EmployeeProfileUpdate] = None


class UserUpdateAdmin(BaseModel):
    email: Optional[EmailStr] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None
    admin_profile: Optional[AdminProfileUpdate] = None


# Response schemas
class ClientProfileResponse(ClientProfileBase):
    created_at: datetime

    model_config = {"from_attributes": True}


class EmployeeProfileResponse(EmployeeProfileBase):
    created_at: datetime

    model_config = {"from_attributes": True}


class AdminProfileResponse(BaseModel):
    created_at: datetime

    model_config = {"from_attributes": True}


class UserResponse(UserBase):
    user_id: UUID
    role: UserRoleEnum
    created_at: datetime
    updated_at: datetime
    
    # Optional profile data based on role
    client_profile: Optional[ClientProfileResponse] = None
    employee_profile: Optional[EmployeeProfileResponse] = None
    admin_profile: Optional[AdminProfileResponse] = None

    model_config = {"from_attributes": True}


# List responses
class UserListResponse(BaseModel):
    data: List[UserResponse]
    total: int
    skip: int
    limit: int
    hasMore: bool


# Legacy schemas for backwards compatibility
class User(UserResponse):
    pass


class UserInDB(UserBase):
    user_id: UUID
    password_hash: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}