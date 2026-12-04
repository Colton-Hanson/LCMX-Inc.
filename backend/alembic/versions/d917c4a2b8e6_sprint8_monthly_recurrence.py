"""Sprint 8: monthly recurring expenses and due dates."""
from alembic import op
import sqlalchemy as sa

revision = "d917c4a2b8e6"
down_revision = "c83a6b7d12e4"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("expenses", sa.Column("due_date", sa.Date(), nullable=True))
    op.add_column("expenses", sa.Column("repeats_monthly", sa.Boolean(), server_default=sa.false(), nullable=False))
    op.add_column("expenses", sa.Column("next_due_date", sa.Date(), nullable=True))
    op.add_column("expenses", sa.Column("recurrence_source_id", sa.BigInteger(), nullable=True))
    op.create_foreign_key("fk_expenses_recurrence_source", "expenses", "expenses", ["recurrence_source_id"], ["id"], ondelete="SET NULL")
    op.create_unique_constraint("uq_expense_recurrence_due", "expenses", ["recurrence_source_id", "due_date"])
    op.create_index("ix_expenses_next_due_date", "expenses", ["next_due_date"])


def downgrade():
    op.drop_index("ix_expenses_next_due_date", table_name="expenses")
    op.drop_constraint("uq_expense_recurrence_due", "expenses", type_="unique")
    op.drop_constraint("fk_expenses_recurrence_source", "expenses", type_="foreignkey")
    for column in ("recurrence_source_id", "next_due_date", "repeats_monthly", "due_date"):
        op.drop_column("expenses", column)
