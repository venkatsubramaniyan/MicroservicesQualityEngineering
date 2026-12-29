from sqlalchemy import Boolean, CheckConstraint, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Product(Base):
    __tablename__ = "products"

    __table_args__ = (
        CheckConstraint(
            "unit_price >= 0",
            name="ck_products_unit_price_non_negative",
        ),
    )

    product_id: Mapped[str] = mapped_column(
        String(20), primary_key=True
    )
    name: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    unit_price: Mapped[int] = mapped_column(
        Integer, nullable=False
    )
    currency: Mapped[str] = mapped_column(
        String(3), nullable=False
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False
    )