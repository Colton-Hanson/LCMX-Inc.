"""Track who actually creates an expense (not necessarily its payer)."""
from alembic import op
import sqlalchemy as sa

revision = "a42c6d9e81f3"
down_revision = "d917c4a2b8e6"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("expenses", sa.Column("created_by", sa.BigInteger(), nullable=True))
    op.create_foreign_key("fk_expenses_created_by", "expenses", "users", ["created_by"], ["id"])


def downgrade():
    op.drop_constraint("fk_expenses_created_by", "expenses", type_="foreignkey")
    op.drop_column("expenses", "created_by")
