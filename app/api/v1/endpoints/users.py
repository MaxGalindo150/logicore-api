from typing import Any, Union
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app import models, schemas, services
from app.api import deps
from app.models.user import UserRoleEnum
from app.utils.logger import logger

router = APIRouter()


@router.get("/list", response_model=schemas.UserListResponse)
async def read_users(
    db: AsyncSession = Depends(deps.get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    role: UserRoleEnum = Query(None),
    is_active: bool = Query(None),
    current_user: models.User = Depends(deps.get_current_active_admin),
) -> schemas.UserListResponse:
    """
    Retrieve users with pagination and filters. (Admin only)
    """
    # Get total count
    total_users = await services.user.count(db, role=role, is_active=is_active)
    
    # Get paginated users
    users = await services.user.get_multi(
        db, skip=skip, limit=limit, role=role, is_active=is_active
    )
    
    logger.info(f"Retrieved {len(users)} users (skip={skip}, limit={limit}, total={total_users})")
    
    return schemas.UserListResponse(
        data=users,
        total=total_users,
        skip=skip,
        limit=limit,
        hasMore=skip + len(users) < total_users
    )


@router.post("/client", response_model=schemas.UserResponse)
async def create_client_user(
    *,
    db: AsyncSession = Depends(deps.get_db),
    user_in: schemas.UserCreateClient,
    current_user: models.User = Depends(deps.get_current_active_admin),
) -> schemas.UserResponse:
    """Create new client user with client profile. (Admin only)"""
    # Check if email already exists
    existing_user = await services.user.get_by_email(db, email=user_in.email)
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="A user with this email already exists in the system.",
        )
    
    user = await services.user.create_client(db, obj_in=user_in)
    logger.info(f"Created client user: {user.email} ({user.user_id})")
    return user


@router.post("/employee", response_model=schemas.UserResponse)
async def create_employee_user(
    *,
    db: AsyncSession = Depends(deps.get_db),
    user_in: schemas.UserCreateEmployee,
    current_user: models.User = Depends(deps.get_current_active_admin),
) -> schemas.UserResponse:
    """Create new employee user with employee profile. (Admin only)"""
    # Check if email already exists
    existing_user = await services.user.get_by_email(db, email=user_in.email)
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="A user with this email already exists in the system.",
        )
    
    user = await services.user.create_employee(db, obj_in=user_in)
    logger.info(f"Created employee user: {user.email} ({user.user_id})")
    return user


@router.post("/admin", response_model=schemas.UserResponse)
async def create_admin_user(
    *,
    db: AsyncSession = Depends(deps.get_db),
    user_in: schemas.UserCreateAdmin,
    current_user: models.User = Depends(deps.get_current_active_admin),
) -> schemas.UserResponse:
    """Create new admin user with admin profile. (Admin only)"""
    # Check if email already exists
    existing_user = await services.user.get_by_email(db, email=user_in.email)
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="A user with this email already exists in the system.",
        )
    
    user = await services.user.create_admin(db, obj_in=user_in)
    logger.info(f"Created admin user: {user.email} ({user.user_id})")
    return user


@router.get("/me", response_model=schemas.UserResponse)
async def read_user_me(
    db: AsyncSession = Depends(deps.get_db),
    current_user: models.User = Depends(deps.get_current_active_user),
) -> schemas.UserResponse:
    """Get current user with profile data."""
    # Re-fetch user with profile data
    user = await services.user.get(db, user_id=current_user.user_id)
    return user


@router.get("/{user_id}", response_model=schemas.UserResponse)
async def read_user_by_id(
    user_id: UUID,
    db: AsyncSession = Depends(deps.get_db),
    current_user: models.User = Depends(deps.get_current_active_user),
) -> schemas.UserResponse:
    """Get a specific user by id with profile data."""
    user = await services.user.get(db, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Permission checks
    if user.user_id == current_user.user_id:
        return user  # Users can see their own profile
    
    if not services.user.is_admin(current_user):
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    return user


@router.put("/{user_id}")
async def update_user(
    *,
    db: AsyncSession = Depends(deps.get_db),
    user_id: UUID,
    user_in: Union[schemas.UserUpdateClient, schemas.UserUpdateEmployee, schemas.UserUpdateAdmin],
    current_user: models.User = Depends(deps.get_current_active_admin),
) -> schemas.UserResponse:
    """Update a user based on their role. (Admin only)"""
    user = await services.user.get(db, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check email uniqueness if being updated
    if hasattr(user_in, 'email') and user_in.email and user_in.email != user.email:
        existing_user = await services.user.get_by_email(db, email=user_in.email)
        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="A user with this email already exists in the system.",
            )
    
    # Route to appropriate update method based on user role
    if user.role == UserRoleEnum.client:
        updated_user = await services.user.update_client(db, db_obj=user, obj_in=user_in)
    elif user.role == UserRoleEnum.employee:
        updated_user = await services.user.update_employee(db, db_obj=user, obj_in=user_in)
    elif user.role == UserRoleEnum.admin:
        updated_user = await services.user.update_admin(db, db_obj=user, obj_in=user_in)
    else:
        raise HTTPException(status_code=400, detail="Invalid user role")
    
    logger.info(f"Updated user: {updated_user.email} ({updated_user.user_id})")
    return updated_user


@router.delete("/{user_id}")
async def delete_user(
    *,
    db: AsyncSession = Depends(deps.get_db),
    user_id: UUID,
    current_user: models.User = Depends(deps.get_current_active_admin),
) -> dict:
    """Delete a user and their profile. (Admin only)"""
    user = await services.user.get(db, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Prevent deleting the current admin user
    if user.user_id == current_user.user_id:
        raise HTTPException(
            status_code=400, detail="Cannot delete your own user account"
        )
    
    await services.user.remove(db, user_id=user_id)
    logger.info(f"Deleted user: {user.email} ({user.user_id})")
    return {"message": "User deleted successfully"}