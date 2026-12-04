"""Separate administrative sessions from ordinary user sessions."""
from alembic import op
import sqlalchemy as sa

revision = 'e75f9a2b14c6'
down_revision = 'c64e8f1a03b5'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'admin_sessions',
        sa.Column('id', sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column('admin_id', sa.BigInteger(), sa.ForeignKey('admin_users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('token_hash', sa.String(255), nullable=False, unique=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('revoked', sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.create_index('ix_admin_sessions_admin_id', 'admin_sessions', ['admin_id'])


def downgrade():
    op.drop_table('admin_sessions')
