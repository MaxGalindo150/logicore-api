from typing import Any, Generic, TypeVar
from pydantic import BaseModel

DataType = TypeVar("DataType")


class Response(BaseModel, Generic[DataType]):
    """Generic response wrapper for API responses."""
    data: DataType
    message: str = "Success" 
    success: bool = True