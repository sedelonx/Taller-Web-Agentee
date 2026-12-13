"""add password hash to usuarios

Revision ID: 9a1b2c3d4e5f
Revises: f8542e0e75ca
Create Date: 2026-12-09 00:00:00.000000

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "9a1b2c3d4e5f"
down_revision: str | Sequence[str] | None = "f8542e0e75ca"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Agrega el hash de contraseña usado por el login."""
    with op.batch_alter_table("usuarios") as batch_op:
        batch_op.add_column(
            sa.Column("password_hash", sa.String(length=255), nullable=True)
        )


def downgrade() -> None:
    """Quita el hash de contraseña."""
    with op.batch_alter_table("usuarios") as batch_op:
        batch_op.drop_column("password_hash")
