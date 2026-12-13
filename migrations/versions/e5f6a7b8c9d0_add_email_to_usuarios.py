"""add email to usuarios

Revision ID: e5f6a7b8c9d0
Revises: b7f3a1c9d2e4
Create Date: 2026-12-13 00:00:00.000000

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e5f6a7b8c9d0"
down_revision: str | Sequence[str] | None = "b7f3a1c9d2e4"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Agrega el email único usado para iniciar sesión."""
    op.add_column(
        "usuarios",
        sa.Column("email", sa.String(length=255), nullable=True),
    )
    op.create_index(
        "uq_usuarios_email",
        "usuarios",
        ["email"],
        unique=True,
    )


def downgrade() -> None:
    """Quita el email de los usuarios."""
    op.drop_index("uq_usuarios_email", table_name="usuarios")
    op.drop_column("usuarios", "email")
