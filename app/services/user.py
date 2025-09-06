from typing import List, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import joinedload
from sqlalchemy import func

from app.core.security import get_password_hash, verify_password
from app.models import User, UserRoleEnum, Client, Admin, Employee
from app.schemas.user import (
    UserCreateClient, UserCreateEmployee, UserCreateAdmin,
    UserUpdateClient, UserUpdateEmployee, UserUpdateAdmin
)


class CRUDUser:
    """Unified CRUD service for users with role-based profile management"""

    async def get(self, db: AsyncSession, *, user_id: UUID) -> Optional[User]:
        """Get user by ID with profile data"""
        stmt = (
            select(User)
            .options(
                joinedload(User.client_profile),
                joinedload(User.admin_profile),
                joinedload(User.employee_profile)
            )
            .where(User.user_id == user_id)
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_email(self, db: AsyncSession, *, email: str) -> Optional[User]:
        """Get user by email with profile data"""
        stmt = (
            select(User)
            .options(
                joinedload(User.client_profile),
                joinedload(User.admin_profile),
                joinedload(User.employee_profile)
            )
            .where(User.email == email)
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_multi(
        self, 
        db: AsyncSession, 
        *, 
        skip: int = 0, 
        limit: int = 100,
        role: Optional[UserRoleEnum] = None,
        is_active: Optional[bool] = None
    ) -> List[User]:
        """Get multiple users with optional filters"""
        stmt = (
            select(User)
            .options(
                joinedload(User.client_profile),
                joinedload(User.admin_profile),
                joinedload(User.employee_profile)
            )
        )
        
        if role:
            stmt = stmt.where(User.role == role)
        if is_active is not None:
            stmt = stmt.where(User.is_active == is_active)
            
        stmt = stmt.offset(skip).limit(limit)
        result = await db.execute(stmt)
        return result.scalars().all()

    async def count(
        self, 
        db: AsyncSession,
        role: Optional[UserRoleEnum] = None,
        is_active: Optional[bool] = None
    ) -> int:
        """Count users with optional filters"""
        stmt = select(func.count(User.user_id))
        
        if role:
            stmt = stmt.where(User.role == role)
        if is_active is not None:
            stmt = stmt.where(User.is_active == is_active)
            
        result = await db.execute(stmt)
        return result.scalar()

    async def create_client(self, db: AsyncSession, *, obj_in: UserCreateClient) -> User:
        """Create user with client profile"""
        # Create user
        db_user = User(
            email=obj_in.email,
            password_hash=get_password_hash(obj_in.password),
            first_name=obj_in.first_name,
            last_name=obj_in.last_name,
            phone=obj_in.phone,
            role=UserRoleEnum.client,
            is_active=obj_in.is_active,
        )
        db.add(db_user)
        await db.flush()  # Flush to get user_id
        
        # Create client profile
        client_profile = Client(
            user_id=db_user.user_id,
            company_name=obj_in.client_profile.company_name,
            tax_id=obj_in.client_profile.tax_id,
            billing_address=obj_in.client_profile.billing_address,
        )
        db.add(client_profile)
        
        await db.commit()
        await db.refresh(db_user)
        return await self.get(db, user_id=db_user.user_id)

    async def create_employee(self, db: AsyncSession, *, obj_in: UserCreateEmployee) -> User:
        """Create user with employee profile"""
        # Create user
        db_user = User(
            email=obj_in.email,
            password_hash=get_password_hash(obj_in.password),
            first_name=obj_in.first_name,
            last_name=obj_in.last_name,
            phone=obj_in.phone,
            role=UserRoleEnum.employee,
            is_active=obj_in.is_active,
        )
        db.add(db_user)
        await db.flush()  # Flush to get user_id
        
        # Create employee profile
        employee_profile = Employee(
            user_id=db_user.user_id,
            employee_id=obj_in.employee_profile.employee_id,
            shift=obj_in.employee_profile.shift,
            position=obj_in.employee_profile.position,
        )
        db.add(employee_profile)
        
        await db.commit()
        await db.refresh(db_user)
        return await self.get(db, user_id=db_user.user_id)

    async def create_admin(self, db: AsyncSession, *, obj_in: UserCreateAdmin) -> User:
        """Create user with admin profile"""
        # Create user
        db_user = User(
            email=obj_in.email,
            password_hash=get_password_hash(obj_in.password),
            first_name=obj_in.first_name,
            last_name=obj_in.last_name,
            phone=obj_in.phone,
            role=UserRoleEnum.admin,
            is_active=obj_in.is_active,
        )
        db.add(db_user)
        await db.flush()  # Flush to get user_id
        
        # Create admin profile
        admin_profile = Admin(user_id=db_user.user_id)
        db.add(admin_profile)
        
        await db.commit()
        await db.refresh(db_user)
        return await self.get(db, user_id=db_user.user_id)

    async def update_client(
        self, db: AsyncSession, *, db_obj: User, obj_in: UserUpdateClient
    ) -> User:
        """Update user with client profile"""
        # Update user fields
        user_data = obj_in.model_dump(exclude_unset=True, exclude={'client_profile'})
        for field, value in user_data.items():
            setattr(db_obj, field, value)
        
        # Update client profile if provided
        if obj_in.client_profile and db_obj.client_profile:
            profile_data = obj_in.client_profile.model_dump(exclude_unset=True)
            for field, value in profile_data.items():
                setattr(db_obj.client_profile, field, value)
        
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update_employee(
        self, db: AsyncSession, *, db_obj: User, obj_in: UserUpdateEmployee
    ) -> User:
        """Update user with employee profile"""
        # Update user fields
        user_data = obj_in.model_dump(exclude_unset=True, exclude={'employee_profile'})
        for field, value in user_data.items():
            setattr(db_obj, field, value)
        
        # Update employee profile if provided
        if obj_in.employee_profile and db_obj.employee_profile:
            profile_data = obj_in.employee_profile.model_dump(exclude_unset=True)
            for field, value in profile_data.items():
                setattr(db_obj.employee_profile, field, value)
        
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update_admin(
        self, db: AsyncSession, *, db_obj: User, obj_in: UserUpdateAdmin
    ) -> User:
        """Update user with admin profile"""
        # Update user fields
        user_data = obj_in.model_dump(exclude_unset=True, exclude={'admin_profile'})
        for field, value in user_data.items():
            setattr(db_obj, field, value)
        
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def remove(self, db: AsyncSession, *, user_id: UUID) -> Optional[User]:
        """Delete user (profiles will be cascade deleted)"""
        user = await self.get(db, user_id=user_id)
        if user:
            await db.delete(user)
            await db.commit()
        return user

    async def authenticate(self, db: AsyncSession, *, email: str, password: str) -> Optional[User]:
        """Authenticate user"""
        user = await self.get_by_email(db, email=email)
        if not user:
            return None
        if not verify_password(password, user.password_hash):
            return None
        return user

    def is_active(self, user: User) -> bool:
        return user.is_active

    def is_admin(self, user: User) -> bool:
        return user.role == UserRoleEnum.admin

    def is_client(self, user: User) -> bool:
        return user.role == UserRoleEnum.client

    def is_employee(self, user: User) -> bool:
        return user.role == UserRoleEnum.employee


user = CRUDUser()