"""Monthly recurrence: actual ledger writes, balances, and repeat-run safety."""
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.expenses import ExpenseCreate
from app.services.expense_persistence import create_expense_transaction
from app.services.recurring_expenses import process_due_expenses
from models import Balance, Expense
from test_expense_integration import data  # existing isolated PostgreSQL fixture


def test_recurring_requires_due_date():
    with pytest.raises(ValidationError):
        ExpenseCreate(group_id=1, description='Rent', amount='1200', paid_by=1,
                      participant_ids=[1, 2], repeats_monthly=True)


def test_recurring_catchup_and_no_duplicates(data):
    db = data['db']
    group_id = data['group'].id
    alice, bob = data['alice'].id, data['bob'].id
    payload = ExpenseCreate(group_id=group_id, description='Rent', amount='1200',
                            paid_by=alice, participant_ids=[alice, bob], category='rent',
                            due_date=date(2026, 1, 31), repeats_monthly=True)
    source = create_expense_transaction(payload, {alice: Decimal('600'), bob: Decimal('600')}, db)
    source_id = source.id
    assert source.next_due_date == date(2026, 2, 28)
    assert process_due_expenses(db, through=date(2026, 3, 31), group_id=group_id)['created'] == 2
    assert process_due_expenses(db, through=date(2026, 3, 31), group_id=group_id)['created'] == 0
    copies = db.query(Expense).filter_by(recurrence_source_id=source_id).order_by(Expense.due_date).all()
    assert [copy.due_date for copy in copies] == [date(2026, 2, 28), date(2026, 3, 31)]
    assert all(not copy.repeats_monthly and copy.amount == Decimal('1200') for copy in copies)
    assert db.get(Expense, source_id).next_due_date == date(2026, 4, 30)
    assert db.query(Balance).filter_by(group_id=group_id).one().debt == Decimal('1800')
