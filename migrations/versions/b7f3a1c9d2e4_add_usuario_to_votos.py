"""add usuario to votos

Revision ID: b7f3a1c9d2e4
Revises: 9a1b2c3d4e5f
Create Date: 2026-12-09 00:00:00.000000

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b7f3a1c9d2e4"
down_revision: str | Sequence[str] | None = "9a1b2c3d4e5f"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Agrega el usuario que emite el voto y evita votos duplicados."""
    with op.batch_alter_table("votos", recreate="always") as batch_op:
        batch_op.add_column(
            sa.Column("usuario_id", sa.Integer(), nullable=False)
        )
        batch_op.create_foreign_key(
            "fk_votos_usuario_id_usuarios",
            "usuarios",
            ["usuario_id"],
            ["id"],
        )
        batch_op.create_unique_constraint(
            "uq_votos_votable_usuario",
            ["votable_id", "usuario_id"],
        )


def downgrade() -> None:
    """Quita el usuario del voto."""
    with op.batch_alter_table("votos", recreate="always") as batch_op:
        batch_op.drop_constraint(
            "uq_votos_votable_usuario",
            type_="unique",
        )
        batch_op.drop_constraint(
            "fk_votos_usuario_id_usuarios",
            type_="foreignkey",
        )
        batch_op.drop_column("usuario_id")
