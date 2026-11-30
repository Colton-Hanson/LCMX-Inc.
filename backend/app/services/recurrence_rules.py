"""Pure monthly recurring-bill scheduling helpers; no DB or background job.

An eventual daily worker should persist a unique (recurrence_id, month_key)
inside the same transaction as expense creation to prevent duplicate copies.
"""
from calendar import monthrange
from datetime import date, datetime


class RecurrenceRuleError(ValueError):
    pass


def monthly_date(year: int, month: int, due_day: int):
    """Clamp a requested day 29–31 to the last day of shorter months."""
    if (not all(isinstance(n, int) and not isinstance(n, bool) for n in (year, month, due_day))
            or year < 1 or not 1 <= month <= 12 or not 1 <= due_day <= 31):
        raise RecurrenceRuleError('Invalid monthly recurrence date.')
    return date(year, month, min(due_day, monthrange(year, month)[1]))


def next_monthly_occurrence(after: date, *, due_day: int):
    """First occurrence strictly after the supplied calendar day."""
    if isinstance(after, datetime) or not isinstance(after, date):
        raise RecurrenceRuleError('After must be a calendar date.')
    this_month = monthly_date(after.year, after.month, due_day)
    if this_month > after:
        return this_month
    year = after.year + (after.month == 12)
    month = 1 if after.month == 12 else after.month + 1
    return monthly_date(year, month, due_day)


def due_months(*, starts_on: date, through: date, due_day: int, existing_keys=()):
    """Yield unprocessed (YYYY-MM, due_date) pairs due within [start, through].

    existing_keys is supplied by persistence (unique constraint still needed).
    No writes or expense creation occur in this helper.
    """
    if (any(isinstance(d, datetime) or not isinstance(d, date) for d in (starts_on, through))
            or through < starts_on):
        raise RecurrenceRuleError('Invalid recurrence window.')
    monthly_date(starts_on.year, starts_on.month, due_day)  # validates day
    known = set(existing_keys)
    year, month = starts_on.year, starts_on.month
    while (year, month) <= (through.year, through.month):
        scheduled = monthly_date(year, month, due_day)
        key = f'{year:04d}-{month:02d}'
        if starts_on <= scheduled <= through and key not in known:
            yield key, scheduled
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
