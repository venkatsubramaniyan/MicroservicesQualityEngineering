from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.reservation import Reservation
from app.models.reservation_item import ReservationItem


class ReservationRepository:
    def __init__(self, session: Session):
        self._session = session

    def create(self, reservation: Reservation) -> Reservation:
        self._session.add(reservation)
        self._session.flush()
        return reservation

    def create_items(
        self,
        items: list[ReservationItem],
    ) -> None:
        self._session.add_all(items)
        self._session.flush()

    def get_by_order_id(
        self,
        order_id: str,
    ) -> Reservation | None:
        statement = select(Reservation).where(
            Reservation.order_id == order_id
        )

        return self._session.scalar(statement)

    def get_by_id_for_update(
        self,
        reservation_id: UUID,
    ) -> Reservation | None:
        statement = (
            select(Reservation)
            .where(
                Reservation.reservation_id == reservation_id
            )
            .with_for_update()
        )

        return self._session.scalar(statement)

    def get_items(
        self,
        reservation_id: UUID,
    ) -> list[ReservationItem]:
        statement = (
            select(ReservationItem)
            .where(
                ReservationItem.reservation_id == reservation_id
            )
            .order_by(ReservationItem.product_id)
        )

        return list(
            self._session.scalars(statement).all()
        )