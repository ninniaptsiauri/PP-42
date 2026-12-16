from pydantic import BaseModel, ConfigDict, Field, EmailStr
from typing import Optional
from enums import SortField, SortOrder

class StudentSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str


class StudentResponseSchema(BaseModel):
    students: list[StudentSchema]


class StudentCreateSchema(BaseModel):
    name: str = Field(min_length=2, max_length=20)
    email: EmailStr = Field(min_length=2, max_length=50)


class StudentUpdateSchema(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=20)
    email: Optional[EmailStr] = Field(default=None, min_length=2, max_length=50)


class PaginationParams(BaseModel):
    limit: int = Field(default=10, ge=1, le=20)
    offset: int = Field(default=0, ge=0)


class StudentQueryParams(PaginationParams):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    sort_by: SortField = SortField.ID
    order: SortOrder = SortOrder.ASC


class StudentPaginatedResponseSchema(BaseModel):
    total: int
    limit: int
    offset: int
    students: list[StudentSchema]