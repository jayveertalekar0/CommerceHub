from sqlalchemy.orm import Mapped, mapped_column
from uuid import UUID
from sqlalchemy import text, DateTime, CheckConstraint
from datetime import datetime
from sqlalchemy import String
from app.db.base import Base

class User(Base):

    __tablename__ = 'users'

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        nullable=False,
        server_default=text("gen_random_uuid()")
    )
    email: Mapped[str] = mapped_column(
        nullable=False,
        unique=True
    )
    password_hash: Mapped[str] = mapped_column(
        nullable=False
    )
    role : Mapped[str] = mapped_column(
        nullable=False,
        server_default="CUSTOMER"
    )
    phone: Mapped[str | None] = mapped_column(String(15))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    first_name: Mapped[str | None] = mapped_column()
    last_name: Mapped[str | None] = mapped_column()

    __table_args__ = (
        CheckConstraint(
            "role in ('CUSTOMER','SELLER','ADMIN')",
            name="check_role_constraint"
        ),
    )

