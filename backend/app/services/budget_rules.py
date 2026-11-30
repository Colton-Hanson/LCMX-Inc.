"""Pure Sprint 8 budget/category rules; database storage is deliberately separate.

OI-09 (whether a mid-month goal edit applies retroactively) remains a team
policy decision. The caller must choose an explicit effective date when saving.
"""
from decimal import Decimal, InvalidOperation

CENT = Decimal('0.01')


class BudgetRuleError(ValueError):
    pass


def money(value, *, allow_zero=False):
    """Return a cents-exact Decimal, rejecting floats, NaN and overprecision."""
    if isinstance(value, (float, bool)):
        raise BudgetRuleError('Money must be supplied as a decimal string or Decimal.')
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise BudgetRuleError('Invalid money amount.') from exc
    if not amount.is_finite() or amount < 0 or (not allow_zero and amount == 0):
        raise BudgetRuleError('Amount must be positive.' if not allow_zero else 'Amount must be non-negative.')
    if amount.as_tuple().exponent < -2 and amount != amount.quantize(CENT):
        raise BudgetRuleError('Amounts cannot exceed two decimal places.')
    return amount.quantize(CENT)


def category_name(value):
    """Normalize user-entered category names; None means uncategorized."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise BudgetRuleError('Category must be text.')
    name = ' '.join(value.split())
    if not name or len(name) > 80:
        raise BudgetRuleError('Category must contain 1–80 characters.')
    return name


def goal_progress(*, goal, spent):
    """Reporting only: over-budget status must NEVER reject/block an expense."""
    target = money(goal)
    actual = money(spent, allow_zero=True)
    remaining = target - actual
    return {
        'goal': target,
        'spent': actual,
        'remaining': remaining,
        'over_budget': actual > target,
        'percent_used': (actual / target * 100).quantize(Decimal('0.01')),
    }


def validate_goal_effective_date(effective_date, *, month_start, month_end):
    """Require explicit effective date until the OI-09 team rule is settled.

    No rule about retroactivity is silently imposed here; storage/permission
    checks and final edit policy belong in the DB-integrated layer.
    """
    if effective_date is None:
        raise BudgetRuleError('Budget goal edit needs an explicit effective date (OI-09).')
    if not (month_start <= effective_date <= month_end):
        raise BudgetRuleError('Effective date must be in the budget month.')
    return effective_date
