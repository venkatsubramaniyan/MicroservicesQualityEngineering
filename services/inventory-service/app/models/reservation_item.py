from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class ReservationItem(Base):
    __tablename__ = "reservation_items"

    __table_args__ = (
        CheckConstraint(
            "quantity > 0",
            name="ck_reservation_item_quantity_positive",
        ),
    )

    reservation_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("reservations.reservation_id"),
        primary_key=True,
    )

    product_id: Mapped[str] = mapped_column(
        String(20),
        ForeignKey("inventory.product_id"),
        primary_key=True,
    )

    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )