"""Database-independent Sprint 8 tests; no migrations or test DB required."""
from datetime import date
from decimal import Decimal
import pytest
from app.services.budget_rules import (BudgetRuleError, category_name, goal_progress,
                                       money, validate_goal_effective_date)
from app.services.analysis_rules import (AnalysisRuleError, month_bounds,
                                         summarize_expenses, validate_date_range)
from app.services.recurrence_rules import (RecurrenceRuleError, due_months,
                                           monthly_date, next_monthly_occurrence)


def test_budget_overrun_is_informational_not_an_error():
    p = goal_progress(goal='100.00', spent='125.50')
    assert p['over_budget'] is True
    assert p['remaining'] == Decimal('-25.50')
    assert p['percent_used'] == Decimal('125.50')


@pytest.mark.parametrize('value', ['NaN', 'Infinity', '-1', '1.234', 1.2, True])
def test_invalid_money(value):
    with pytest.raises(BudgetRuleError):
        money(value)


def test_category_cleanup_and_goal_edit_policy():
    assert category_name('  Home   supplies  ') == 'Home supplies'
    assert category_name(None) is None
    with pytest.raises(BudgetRuleError, match='OI-09'):
        validate_goal_effective_date(None, month_start=date(2026, 11, 1), month_end=date(2026, 11, 30))
    assert validate_goal_effective_date(date(2026, 11, 15), month_start=date(2026, 11, 1), month_end=date(2026, 11, 30)) == date(2026, 11, 15)


def test_analysis_calendar_range_and_empty_result():
    assert month_bounds(2024, 2) == (date(2024, 2, 1), date(2024, 2, 29))
    validate_date_range(date(2026, 1, 31), date(2026, 12, 31))
    with pytest.raises(AnalysisRuleError):
        validate_date_range(date(2026, 1, 1), date(2027, 1, 1))
    result = summarize_expenses([], start=date(2026, 11, 1), end=date(2026, 11, 30))
    assert result['total'] == 0 and result['count'] == 0


def test_analysis_category_and_month_totals():
    rows = [
        {'date': date(2026, 11, 1), 'amount': '3.25', 'category': 'Food'},
        {'date': date(2026, 11, 30), 'amount': '1.75', 'category': 'Food'},
        {'date': date(2026, 12, 1), 'amount': '7.00', 'category': 'Travel'},
    ]
    r = summarize_expenses(rows, start=date(2026, 11, 1), end=date(2026, 11, 30))
    assert r['total'] == Decimal('5.00')
    assert r['by_category'] == {'Food': Decimal('5.00')}
    assert r['by_month'] == {'2026-11': Decimal('5.00')}


def test_month_end_recurrence_and_year_change():
    assert monthly_date(2028, 2, 31) == date(2028, 2, 29)
    assert monthly_date(2027, 2, 31) == date(2027, 2, 28)
    assert next_monthly_occurrence(date(2026, 12, 31), due_day=31) == date(2027, 1, 31)
    assert next_monthly_occurrence(date(2026, 2, 1), due_day=31) == date(2026, 2, 28)


def test_recurrence_existing_occurrence_keys_not_repeated():
    result = list(due_months(starts_on=date(2026, 1, 1), through=date(2026, 3, 31),
                             due_day=31, existing_keys={'2026-02'}))
    assert result == [('2026-01', date(2026, 1, 31)), ('2026-03', date(2026, 3, 31))]
    assert list(due_months(starts_on=date(2026, 1, 1), through=date(2026, 2, 28),
                           due_day=31, existing_keys={'2026-01', '2026-02'})) == []


def test_recurrence_rejects_bad_due_day():
    with pytest.raises(RecurrenceRuleError):
        monthly_date(2026, 12, 32)
