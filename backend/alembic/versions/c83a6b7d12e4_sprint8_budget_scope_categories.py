"""Sprint 8 custom expense and budget categories, personal and per-member goals."""
from alembic import op
import sqlalchemy as sa

revision = "c83a6b7d12e4"
down_revision = "e2b7a4c19d20"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_constraint("ck_expenses_category", "expenses", type_="check")
    op.alter_column("expenses", "category", existing_type=sa.String(20), type_=sa.String(30))
    op.create_check_constraint("ck_expenses_category", "expenses", "length(trim(category)) > 0 AND category <> 'overall'")
    op.drop_constraint("ck_budget_item_category", "budget_items", type_="check")
    op.alter_column("budget_items", "category", existing_type=sa.String(20), type_=sa.String(30))
    op.create_check_constraint("ck_budget_item_category", "budget_items", "length(trim(category)) > 0")
    op.add_column("budgets", sa.Column("user_id", sa.BigInteger(), nullable=True))
    op.create_foreign_key("fk_budgets_user_id", "budgets", "users", ["user_id"], ["id"], ondelete="CASCADE")
    op.alter_column("budgets", "group_id", existing_type=sa.BigInteger(), nullable=True)
    op.create_unique_constraint("uq_budgets_user_period", "budgets", ["user_id", "period"])
    op.create_check_constraint("ck_budgets_owner", "budgets", "(group_id IS NULL) <> (user_id IS NULL)")
    op.add_column("budget_items", sa.Column("per_person", sa.Boolean(), nullable=False, server_default=sa.false()))


def downgrade():
    # Refuse to silently discard personal goals or custom categories.
    bind = op.get_bind()
    if bind.execute(sa.text("SELECT count(*) FROM budgets WHERE user_id IS NOT NULL")).scalar_one():
        raise RuntimeError("Personal budgets exist; migrate them explicitly before downgrade.")
    if bind.execute(sa.text("SELECT count(*) FROM budget_items WHERE per_person OR category NOT IN ('overall','food','rent','entertainment','other')")).scalar_one() or bind.execute(sa.text("SELECT count(*) FROM expenses WHERE category NOT IN ('food','rent','entertainment','other')")).scalar_one():
        raise RuntimeError("Custom categories or per-person goals exist; migrate them before downgrade.")
    op.drop_column("budget_items", "per_person")
    op.drop_constraint("ck_budgets_owner", "budgets", type_="check")
    op.drop_constraint("uq_budgets_user_period", "budgets", type_="unique")
    op.alter_column("budgets", "group_id", existing_type=sa.BigInteger(), nullable=False)
    op.drop_constraint("fk_budgets_user_id", "budgets", type_="foreignkey")
    op.drop_column("budgets", "user_id")
    op.drop_constraint("ck_budget_item_category", "budget_items", type_="check")
    op.alter_column("budget_items", "category", existing_type=sa.String(30), type_=sa.String(20))
    op.create_check_constraint("ck_budget_item_category", "budget_items", "category IN ('overall','food','rent','entertainment','other')")
    op.drop_constraint("ck_expenses_category", "expenses", type_="check")
    op.alter_column("expenses", "category", existing_type=sa.String(30), type_=sa.String(20))
    op.create_check_constraint("ck_expenses_category", "expenses", "category IN ('food','rent','entertainment','other')")
