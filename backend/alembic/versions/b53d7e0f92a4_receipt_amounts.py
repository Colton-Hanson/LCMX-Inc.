"""Persist reviewed receipt-wide totals and adjustments."""
from alembic import op
import sqlalchemy as sa

revision = 'b53d7e0f92a4'
down_revision = 'a42c6d9e81f3'
branch_labels = None
depends_on = None

FIELDS = ('subtotal', 'tax', 'tip', 'fees', 'discount', 'total')


def upgrade():
    for field in FIELDS:
        # The parallel database branch may already have added shared columns.
        op.execute(f'ALTER TABLE receipts ADD COLUMN IF NOT EXISTS {field} NUMERIC(10, 2)')


def downgrade():
    for field in reversed(FIELDS):
        op.drop_column('receipts', field)
