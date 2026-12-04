"""Merge Sprint 8 receipt migrations without losing either branch's values."""
from alembic import op

revision = 'f86a0b3c25d7'
down_revision = ('e75f9a2b14c6', 'e4d3ab3ef590')
branch_labels = None
depends_on = None


def upgrade():
    # PostgreSQL transactional DDL: reject conflicting non-null values before
    # changing data. Both predecessor migrations now tolerate shared columns.
    op.execute('''DO $$ BEGIN
        IF EXISTS (SELECT 1 FROM receipts WHERE discount IS NOT NULL
                   AND discounts IS NOT NULL AND discount <> discounts) THEN
            RAISE EXCEPTION 'Conflicting receipt discount values; reconcile before upgrading';
        END IF;
    END; $$''')
    op.execute('UPDATE receipts SET discounts = discount WHERE discounts IS NULL AND discount IS NOT NULL')
    op.drop_column('receipts', 'discount')


def downgrade():
    # A downgrade into either sibling can remove columns used by the other.
    # Preserve financial data rather than guess which branch owns it.
    raise RuntimeError('Restore a pre-merge database backup instead of downgrading this merge.')
