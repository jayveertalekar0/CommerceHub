
"""create users table

Revision ID: 3de84934f93a
Revises:
Create Date: 2026-08-10 14:40:29.339797

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "3de84934f93a"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    # Create users table
    op.create_table(
        "users",
        sa.Column(
            "id",
            sa.Uuid(),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column(
            "email",
            sa.String(),
            nullable=False,
        ),
        sa.Column(
            "password_hash",
            sa.String(),
            nullable=False,
        ),
        sa.Column(
            "role",
            sa.String(),
            server_default="CUSTOMER",
            nullable=False,
        ),
        sa.Column(
            "phone",
            sa.String(length=15),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "first_name",
            sa.String(),
            nullable=True,
        ),
        sa.Column(
            "last_name",
            sa.String(),
            nullable=True,
        ),
        sa.CheckConstraint(
            "role in ('CUSTOMER','SELLER','ADMIN')",
            name="check_role_constraint",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )

    # Function used by the updated_at trigger
    op.execute("""
        CREATE OR REPLACE FUNCTION update_updated_at()
        RETURNS TRIGGER
        LANGUAGE plpgsql
        AS $$
        BEGIN
            NEW.updated_at = CURRENT_TIMESTAMP;
            RETURN NEW;
        END;
        $$;
    """)

    # Automatically update updated_at whenever a user row changes
    op.execute("""
        CREATE TRIGGER set_users_updated_at
        BEFORE UPDATE ON users
        FOR EACH ROW
        EXECUTE FUNCTION update_updated_at();
    """)


def downgrade() -> None:
    """Downgrade schema."""

    # Remove trigger first
    op.execute("""
        DROP TRIGGER IF EXISTS set_users_updated_at ON users;
    """)

    # Remove trigger function
    op.execute("""
        DROP FUNCTION IF EXISTS update_updated_at();
    """)

    # Remove users table
    op.drop_table("users")
