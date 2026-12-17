from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric

from app.database import Base
from sqlalchemy.orm import mapped_column, Mapped, relationship

from app.models.carts import CartItem


class Product(Base):
    __tablename__ = "products"

    id : Mapped[int] = mapped_column(primary_key=True)
    name : Mapped[str] = mapped_column(nullable=False)
    description : Mapped[str | None] = mapped_column(nullable=True)
    price : Mapped[Decimal] = mapped_column(Numeric(10,2),nullable=False)
    store_id : Mapped[int] = mapped_column(ForeignKey("store.id"), nullable=False)

    store : Mapped["Store"] = relationship(back_populates="products")
    cart_items : Mapped[list["CartItem"]] = relationship(back_populates="products")
