from pydantic import BaseModel, Field, field_validator

from app.schemas.enums import TransactionType


class CategoryBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    type: TransactionType

    @field_validator("name", mode="before")
    @classmethod
    def normalize_name(cls, value):
        if isinstance(value, str):
            return value.strip()

        return value


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(CategoryBase):
    pass


class CategoryResponse(BaseModel):
    id: int
    name: str
    type: TransactionType

    class Config:
        from_attributes = True
