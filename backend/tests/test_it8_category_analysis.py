"""Sprint 8 Phase 1 contract tests (no external database required)."""
import pytest
from pydantic import ValidationError

from app.api.routes.analysis import months_in_range
from app.schemas.expenses import ExpenseCreate


def make_payload(**changes):
    data = dict(group_id=1, description="Lunch", amount="20.00", paid_by=1, participant_ids=[1])
    data.update(changes)
    return data


def test_expense_category_normalizes():
    expense = ExpenseCreate(**make_payload(category=" FOOD "))
    assert expense.category == "food"


def test_expense_category_is_optional():
    assert ExpenseCreate(**make_payload()).category is None


def test_custom_category():
    assert ExpenseCreate(**make_payload(category=" Pet Care ")).category == "pet care"


@pytest.mark.parametrize("invalid", ["x" * 31, "", "overall", "rent; DROP TABLE expenses"])
def test_invalid_category_rejected(invalid):
    with pytest.raises(ValidationError):
        ExpenseCreate(**make_payload(category=invalid))


def test_month_range_inclusive_and_year_boundary():
    assert months_in_range("2026-11", "2027-02") == ["2026-11", "2026-12", "2027-01", "2027-02"]


def test_single_month():
    assert months_in_range("2026-12", "2026-12") == ["2026-12"]


@pytest.mark.parametrize("start,end", [
    ("2026-01", "2027-01"), ("2026-02", "2026-01"),
    ("2026-00", "2026-01"), ("2026-13", "2026-13"),
    ("2026-1", "2026-12"), ("not-a-month", "2026-12"),
])
def test_invalid_month_ranges(start, end):
    with pytest.raises(ValueError):
        months_in_range(start, end)
