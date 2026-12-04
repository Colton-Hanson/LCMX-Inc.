"""Sprint 8: persistent private activity and notifications."""
from alembic import op
import sqlalchemy as sa

revision = 'c64e8f1a03b5'
down_revision = 'b53d7e0f92a4'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('activity',
        sa.Column('id', sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column('owner_id', sa.BigInteger(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('actor_id', sa.BigInteger(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('group_id', sa.BigInteger(), sa.ForeignKey('groups.id', ondelete='CASCADE'), nullable=False),
        sa.Column('group_name', sa.String(100), nullable=False),
        sa.Column('event_type', sa.String(40), nullable=False),
        sa.Column('resource_id', sa.BigInteger(), nullable=True),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('amount', sa.Numeric(10, 2), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('is_notification', sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column('is_read', sa.Boolean(), server_default=sa.false(), nullable=False),
    )
    op.create_index('ix_activity_owner_time', 'activity', ['owner_id', 'created_at'])


def downgrade():
    op.drop_table('activity')
