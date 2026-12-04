
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator, model_validator


def normalize_category(value: str | None, *, allow_overall: bool = False) -> str | None:
    if value is None:
        return None
    normalized = " ".join(value.split()).lower()
    if not normalized or len(normalized) > 30:
        raise ValueError("Category must contain 1–30 characters.")
    if normalized == "overall" and not allow_overall:
        raise ValueError("Overall is reserved for a total budget goal.")
    # Keep categories usable as URL path segments in the budget API.
    if any(not (char.isalnum() or char in " -_&'") for char in normalized):
        raise ValueError("Category contains unsupported characters.")
    return normalized


class ExpenseCreate(BaseModel):
    group_id: int = Field(gt=0)
    description: str = Field(min_length=1, max_length=100)
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    paid_by: int = Field(gt=0)
    event_id: int | None = Field(default=None, gt=0)
    category: str | None = None
    due_date: date | None = None
    repeats_monthly: bool = False
    participant_ids: list[int] = Field(min_length=1)
    split_method: str = "even"
    split_values: dict[int, Decimal] | None = None

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Description cannot be blank.")
        return value

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value: Decimal) -> Decimal:
        if not value.is_finite():
            raise ValueError("Amount must be finite.")

        if value != value.quantize(Decimal("0.01")):
            raise ValueError("Amount cannot exceed two decimal places.")

        return value

    @field_validator("category")
    @classmethod
    def validate_category(cls, value: str | None) -> str | None:
        return normalize_category(value)

    @field_validator("participant_ids")
    @classmethod
    def validate_participants(cls, value: list[int]) -> list[int]:
        if any(member_id <= 0 for member_id in value):
            raise ValueError("Participant IDs must be positive.")

        if len(value) != len(set(value)):
            raise ValueError("Duplicate participants are not allowed.")

        return value

    @field_validator("split_method")
    @classmethod
    def validate_method(cls, value: str) -> str:
        if value not in ("even", "custom", "percentage"):
            raise ValueError("Unsupported split method.")

        return value

    @model_validator(mode="after")
    def validate_recurrence(self):
        if self.repeats_monthly and self.due_date is None:
            raise ValueError("A due date is required for monthly recurring expenses.")
        return self
