from typing import List

from sqlalchemy import Integer, String
from sqlalchemy.orm import mapped_column, Mapped, relationship
from app.database import Base, engine


class User(Base):
    __tablename__ = 'users'
    id : Mapped[int] = mapped_column(Integer, primary_key=True)
    username :Mapped[str] = mapped_column(String,unique=True,nullable=False)
    email : Mapped[str] = mapped_column(String,unique=True,nullable=False)
    password_hash : Mapped[str] = mapped_column(String,nullable=False)

    stores : Mapped[list["Store"]] = relationship(back_populates="owner")