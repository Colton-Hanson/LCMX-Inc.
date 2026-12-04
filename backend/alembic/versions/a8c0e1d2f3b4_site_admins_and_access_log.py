"""Site admins and the log of refused admin-boundary crossings.

Revision ID: a8c0e1d2f3b4
Revises: a059c5995ec8
"""
from alembic import op
import sqlalchemy as sa

revision = "a8c0e1d2f3b4"
down_revision = "a059c5995ec8"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "site_admins",
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id"),
    )
    op.create_table(
        "admin_access_log",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("actor_id", sa.BigInteger(), nullable=False),
        sa.Column("path", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["actor_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade():
    op.drop_table("admin_access_log")
    op.drop_table("site_admins")
