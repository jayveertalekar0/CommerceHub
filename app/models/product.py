from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, CheckConstraint

from app.db.database import Base
from sqlalchemy.orm import mapped_column, Mapped, relationship
from app.models.carts import CartItem
from app.models.orders import OrderItem


class Product(Base):
    __tablename__ = "products"

    id : Mapped[int] = mapped_column(primary_key=True)
    name : Mapped[str] = mapped_column(nullable=False)
    description : Mapped[str | None] = mapped_column(nullable=True)
    price : Mapped[Decimal] = mapped_column(Numeric(10,2),nullable=False)
    store_id : Mapped[int] = mapped_column(ForeignKey("store.id"), nullable=False)
    stock : Mapped[int] = mapped_column(default=0, nullable=False)

    store : Mapped["Store"] = relationship(back_populates="products")
    cart_items : Mapped[list["CartItem"]] = relationship(back_populates="products")
    order_items : Mapped[list["OrderItem"]] = relationship(back_populates="product")

    __table_args__ = (
        CheckConstraint("stock >= 0", name="check_product_stock"),
    )