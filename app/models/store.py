from typing import List

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.user import User


class Store(Base):
    __tablename__ = "store"

    __table_args__ = (
        UniqueConstraint("owner_id", "name", name="uq_store_owner_name"),
    )

    id : Mapped[int] = mapped_column(primary_key=True)
    name : Mapped[str] = mapped_column(nullable=False)
    description : Mapped[str | None] = mapped_column(nullable=True)
    owner_id : Mapped[int] = mapped_column(ForeignKey('users.id'), nullable=False)

    owner: Mapped["User"] = relationship(back_populates="stores")
    products : Mapped[list["Product"]] = relationship(back_populates="store")

