from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import schemas, services
from app.api import deps
from app.core import security
from app.core.config import settings

router = APIRouter()


@router.post("/sign-in", response_model=schemas.Token)
async def login_access_token(
    *,
    db: AsyncSession = Depends(deps.get_db),
    credentials: schemas.UserLogin
) -> Any:
    """
    JSON login, get an access token for future requests
    """
    user = await services.user.authenticate(
        db, email=credentials.email, password=credentials.password
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    elif not services.user.is_active(user):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Inactive user"
        )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return {
        "accessToken": security.create_access_token(
            user.user_id, expires_delta=access_token_expires
        ),
        "tokenType": "bearer",
    }


@router.post("/test-token", response_model=schemas.User)
async def test_token(current_user: schemas.User = Depends(deps.get_current_user)) -> Any:
    """
    Test access token
    """
    return current_user

@router.get("/me", response_model=schemas.User)
async def read_me(current_user: schemas.User = Depends(deps.get_current_user)) -> Any:
    """
    Get current user information
    """
    return current_user