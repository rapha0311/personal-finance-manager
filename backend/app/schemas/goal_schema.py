from datetime import date

from pydantic import BaseModel, Field, field_validator


class GoalCreate(BaseModel):
    title: str = Field(min_length=1)
    target_amount: float = Field(gt=0)
    target_date: date | None = None
    description: str | None = None
    category_id: int

    @field_validator("title")
    @classmethod
    def validate_title(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("O título da meta não pode estar vazio")

        return value

    @field_validator("target_date")
    @classmethod
    def validate_target_date(cls, value):
        if value is not None and value < date.today():
            raise ValueError("A data da meta não pode estar no passado")

        return value


class GoalUpdate(BaseModel):

    title: str = Field(min_length=1)
    target_amount: float = Field(gt=0)
    target_date: date | None = None
    description: str | None = None
    category_id: int

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str):
        value = value.strip()

        if not value:
            raise ValueError("O título da meta não pode estar vazio")

        return value

    @field_validator("target_date")
    @classmethod
    def validate_target_date(cls, value):
        if value is not None and value < date.today():
            raise ValueError("A data da meta não pode estar no passado")

        return value
