"""Sprint 8: make group budgets and versioned category goals persistent.

Revision ID: e2b7a4c19d20
Revises: f0d760bffe16

The original budget tables are bare placeholders. If they contain rows, fail
safely rather than guess an effective month or overwrite someone else's data.
"""
from alembic import op
import sqlalchemy as sa

revision = "e2b7a4c19d20"
down_revision = "f0d760bffe16"
branch_labels = None
depends_on = None


def upgrade():
    connection = op.get_bind()
    for table in ("budgets", "budget_items"):
        count = connection.execute(sa.text(f"SELECT count(*) FROM {table}")).scalar_one()
        if count:
            raise RuntimeError(
                f"Cannot upgrade populated placeholder {table}: {count} row(s). "
                "Review and migrate that data explicitly before continuing."
            )

    op.add_column("budgets", sa.Column("period", sa.String(7), nullable=False))
    op.add_column("budgets", sa.Column("created_by", sa.BigInteger(), nullable=False))
    op.add_column("budgets", sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))
    op.create_foreign_key("fk_budgets_created_by", "budgets", "users", ["created_by"], ["id"])
    op.create_unique_constraint("uq_budgets_group_period", "budgets", ["group_id", "period"])
    op.create_check_constraint(
        "ck_budgets_period", "budgets", "period ~ '^[0-9]{4}-(0[1-9]|1[0-2])$'"
    )

    op.add_column("budget_items", sa.Column("category", sa.String(20), nullable=False))
    op.add_column("budget_items", sa.Column("limit_amount", sa.Numeric(10, 2), nullable=False))
    op.add_column("budget_items", sa.Column("effective_on", sa.Date(), nullable=False))
    op.add_column("budget_items", sa.Column("changed_by", sa.BigInteger(), nullable=False))
    op.add_column("budget_items", sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))
    op.create_foreign_key("fk_budget_items_changed_by", "budget_items", "users", ["changed_by"], ["id"])
    op.create_unique_constraint(
        "uq_budget_item_effective", "budget_items", ["budget_id", "category", "effective_on"]
    )
    op.create_check_constraint(
        "ck_budget_item_category", "budget_items",
        "category IN ('overall', 'food', 'rent', 'entertainment', 'other')",
    )
    op.create_check_constraint("ck_budget_item_positive", "budget_items", "limit_amount > 0")
    op.create_index("ix_budget_item_lookup", "budget_items", ["budget_id", "category", "effective_on"])
    # Keep the existing budget_items -> budgets foreign key unchanged.


def downgrade():
    op.drop_index("ix_budget_item_lookup", table_name="budget_items")
    op.drop_constraint("ck_budget_item_positive", "budget_items", type_="check")
    op.drop_constraint("ck_budget_item_category", "budget_items", type_="check")
    op.drop_constraint("uq_budget_item_effective", "budget_items", type_="unique")
    op.drop_constraint("fk_budget_items_changed_by", "budget_items", type_="foreignkey")
    for column in ("created_at", "changed_by", "effective_on", "limit_amount", "category"):
        op.drop_column("budget_items", column)

    op.drop_constraint("ck_budgets_period", "budgets", type_="check")
    op.drop_constraint("uq_budgets_group_period", "budgets", type_="unique")
    op.drop_constraint("fk_budgets_created_by", "budgets", type_="foreignkey")
    for column in ("created_at", "created_by", "period"):
        op.drop_column("budgets", column)
