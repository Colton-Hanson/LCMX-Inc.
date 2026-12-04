from decimal import Decimal
from unittest.mock import Mock

import pytest


@pytest.mark.parametrize('method, members', [('even', [1, 2]), ('percentage', {1: 50, 2: 50}), ('custom', {1: 5, 2: 5})])
def test_seed_updates_balances(monkeypatch, method, members):
    import importlib
    monkeypatch.setenv('DATABASE_URL', 'sqlite:///shared_expense_seed_test')
    seed = importlib.import_module('seed')
    update = Mock()
    monkeypatch.setattr(seed, 'update_balances', update)
    from models import Expense
    expense = Expense(group_id=1, paid_by=1, name='Demo', amount=Decimal('10.00'))
    expense.id = 3
    db = Mock()
    getattr(seed, f'new_expense_with_{method}_splits')(db, members, expense)
    assert expense.created_by == 1
    update.assert_called_once_with(1, 1, {1: Decimal('5.00'), 2: Decimal('5.00')}, db)


def test_admin_bootstrap_does_not_print_rejected_password(monkeypatch, capsys):
    from scripts import make_site_admin
    password = 'private-rejected-password'
    monkeypatch.setattr(make_site_admin.getpass, 'getpass', lambda prompt: password)
    with pytest.raises(SystemExit) as exc:
        make_site_admin.main('staff@example.com')
    assert exc.value.code == 1
    output = capsys.readouterr()
    assert password not in output.err + output.out
    assert 'capital letter' in output.err
