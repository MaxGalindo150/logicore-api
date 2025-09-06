from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class Token(BaseModel):
    accessToken: str
    tokenType: str = "bearer"


class TokenPayload(BaseModel):
    sub: Optional[UUID] = None