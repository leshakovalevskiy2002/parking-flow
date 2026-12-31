"""add_currency_to_payment_session_and_fine_models

Revision ID: 5a22353e0e2a
Revises: 50bac502f5b4
Create Date: 2026-12-31 18:15:01.963931

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5a22353e0e2a'
down_revision: Union[str, Sequence[str], None] = '50bac502f5b4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('fines', sa.Column('currency', sa.String(length=3), server_default=sa.text("'USD'"), nullable=False))
    op.add_column('parking_sessions', sa.Column('currency', sa.String(length=3), server_default=sa.text("'USD'"), nullable=False))
    op.add_column('payments', sa.Column('currency', sa.String(length=3), server_default=sa.text("'USD'"), nullable=False))


def downgrade() -> None:
    op.drop_column('payments', 'currency')
    op.drop_column('parking_sessions', 'currency')
    op.drop_column('fines', 'currency')
