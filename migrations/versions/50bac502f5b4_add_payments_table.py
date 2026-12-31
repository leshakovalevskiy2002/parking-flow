"""add payments table

Revision ID: 50bac502f5b4
Revises: 17dbac9c3eac
Create Date: 2026-12-31 01:17:17.980075

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '50bac502f5b4'
down_revision: Union[str, Sequence[str], None] = '17dbac9c3eac'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('payments',
    sa.Column('user_id', sa.Uuid(), nullable=False),
    sa.Column('purpose', sa.Enum('PARKING_SESSION', 'FINE', name='payment_purpose_enum'), nullable=False),
    sa.Column('target_id', sa.Uuid(), nullable=False),
    sa.Column('amount', sa.Numeric(precision=12, scale=2), nullable=False),
    sa.Column('status', sa.Enum('PENDING', 'SUCCEEDED', 'FAILED', 'CANCELLED', 'REFUNDED', name='payment_status_enum'), server_default='PENDING', nullable=False),
    sa.Column('provider', sa.Enum('INTERNAL', 'PAYPAL', name='payment_provider_enum'), server_default='INTERNAL', nullable=False),
    sa.Column('provider_payment_id', sa.String(length=255), nullable=True),
    sa.Column('idempotency_key', sa.String(length=64), nullable=False),
    sa.Column('paid_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('failure_reason', sa.String(length=255), nullable=True),
    sa.Column('id', sa.Uuid(), server_default=sa.text('gen_random_uuid()'), nullable=False),
    sa.Column('created', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("status <> 'SUCCEEDED' OR paid_at IS NOT NULL", name='ck_succeeded_payment_has_paid_at'),
    sa.CheckConstraint('amount > 0', name='ck_positive_payment_amount'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('idempotency_key')
    )
    op.create_index('ix_payments_purpose_target', 'payments', ['purpose', 'target_id'], unique=False)
    op.create_index(op.f('ix_payments_status'), 'payments', ['status'], unique=False)
    op.create_index('ix_payments_user_created', 'payments', ['user_id', 'created'], unique=False)
    op.create_index('uq_active_payment_per_target', 'payments', ['purpose', 'target_id'], unique=True, postgresql_where=sa.text("status = 'PENDING'"))
    op.create_index('uq_provider_payment_id', 'payments', ['provider', 'provider_payment_id'], unique=True, postgresql_where=sa.text('provider_payment_id IS NOT NULL'))
    op.create_index('uq_succeeded_payment_per_target', 'payments', ['purpose', 'target_id'], unique=True, postgresql_where=sa.text("status = 'SUCCEEDED'"))


def downgrade() -> None:
    op.drop_index('uq_succeeded_payment_per_target', table_name='payments', postgresql_where=sa.text("status = 'SUCCEEDED'"))
    op.drop_index('uq_provider_payment_id', table_name='payments', postgresql_where=sa.text('provider_payment_id IS NOT NULL'))
    op.drop_index('uq_active_payment_per_target', table_name='payments', postgresql_where=sa.text("status = 'PENDING'"))
    op.drop_index('ix_payments_user_created', table_name='payments')
    op.drop_index(op.f('ix_payments_status'), table_name='payments')
    op.drop_index('ix_payments_purpose_target', table_name='payments')
    op.drop_table('payments')
    bind = op.get_bind()
    sa.Enum(name="payment_provider_enum").drop(bind, checkfirst=True)
    sa.Enum(name="payment_status_enum").drop(bind, checkfirst=True)
    sa.Enum(name="payment_purpose_enum").drop(bind, checkfirst=True)
