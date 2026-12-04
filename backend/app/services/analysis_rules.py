"""Pure monthly-analysis range and aggregation helpers (no SQL dependencies)."""
from calendar import monthrange
from datetime import date, datetime, timedelta
from decimal import Decimal
from app.services.budget_rules import BudgetRuleError, money


class AnalysisRuleError(ValueError):
    pass


def validate_date_range(start: date, end: date):
    """Inclusive range spanning at most 12 calendar months, inclusive.

    A 12-month range may start mid-month and end no later than the final day
    of month number 12. The SQL adapter must apply the same authorization.
    """
    if isinstance(start, datetime) or isinstance(end, datetime) or not isinstance(start, date) or not isinstance(end, date):
        raise AnalysisRuleError('Start and end must be dates.')
    if end < start:
        raise AnalysisRuleError('End date cannot precede start date.')
    month_count = (end.year - start.year) * 12 + end.month - start.month + 1
    if month_count > 12:
        raise AnalysisRuleError('Analysis is limited to 12 calendar months.')
    return start, end


def month_bounds(year: int, month: int):
    if not isinstance(year, int) or isinstance(year, bool) or not isinstance(month, int) or isinstance(month, bool) or not (1 <= month <= 12):
        raise AnalysisRuleError('Invalid year or month.')
    return date(year, month, 1), date(year, month, monthrange(year, month)[1])


def summarize_expenses(expenses, *, start: date, end: date):
    """Summarize already-authorized expense records.

    Each row: {'date': date, 'amount': Decimal/string, 'category': str|None}.
    Uses gross expense amount, not a user's individual share. An empty range
    returns zero totals; repository adapters must scope rows to the caller.
    """
    validate_date_range(start, end)
    by_month, by_category = {}, {}
    count, total = 0, Decimal('0.00')
    for row in expenses:
        day = row['date']
        if isinstance(day, datetime) or not isinstance(day, date):
            raise AnalysisRuleError('Expense date must be a date.')
        if not start <= day <= end:
            continue
        try:
            amount = money(row['amount'])
        except BudgetRuleError as exc:
            raise AnalysisRuleError(str(exc)) from exc
        category = row.get('category') or 'Uncategorized'
        key = day.strftime('%Y-%m')
        by_month[key] = by_month.get(key, Decimal('0.00')) + amount
        by_category[category] = by_category.get(category, Decimal('0.00')) + amount
        total += amount
        count += 1
    return {'start': start, 'end': end, 'total': total, 'count': count,
            'by_month': dict(sorted(by_month.items())),
            'by_category': dict(sorted(by_category.items()))}
