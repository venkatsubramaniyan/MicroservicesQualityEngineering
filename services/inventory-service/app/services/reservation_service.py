from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.reservation import Reservation
from app.models.reservation_item import ReservationItem
from app.repositories.inventory_repository import InventoryRepository
from app.repositories.reservation_repository import ReservationRepository
from app.schemas.reservation import (
    ReservationCreateRequest,
    ReservationItemResponse,
    ReservationResponse,
)
from app.services.exceptions import (
    InsufficientStockError,
    InventoryNotFoundError,
    ReservationConflictError,
    ReservationNotFoundError,
)


class ReservationService:
    def __init__(self, session: Session):
        self._session = session
        self._inventory_repository = InventoryRepository(session)
        self._reservation_repository = ReservationRepository(session)

    def _build_response(
        self,
        reservation: Reservation,
        items: list[ReservationItem],
    ) -> ReservationResponse:
        return ReservationResponse(
            reservation_id=reservation.reservation_id,
            order_id=reservation.order_id,
            status=reservation.status,
            items=[
                ReservationItemResponse.model_validate(item)
                for item in items
            ],
        )

    def reserve_stock(
        self,
        request: ReservationCreateRequest,
    ) -> ReservationResponse:
        try:
            existing = self._reservation_repository.get_by_order_id(
                request.order_id
            )

            if existing is not None:
                raise ReservationConflictError(
                    f"Reservation already exists for {request.order_id}"
                )

            reservation = Reservation(
                order_id=request.order_id,
                status="RESERVED",
            )

            self._reservation_repository.create(reservation)

            product_ids = [
                item.product_id for item in request.items
            ]

            inventory_records = (
                self._inventory_repository.get_by_ids_for_update(
                    product_ids
                )
            )

            inventory_by_id = {
                record.product_id: record
                for record in inventory_records
            }

            for item in request.items:
                inventory = inventory_by_id.get(item.product_id)

                if inventory is None:
                    raise InventoryNotFoundError(item.product_id)

                if inventory.available_quantity < item.quantity:
                    raise InsufficientStockError(
                        item.product_id,
                        item.quantity,
                        inventory.available_quantity,
                    )

            reservation_items = []

            for item in request.items:
                inventory = inventory_by_id[item.product_id]

                inventory.available_quantity -= item.quantity
                inventory.reserved_quantity += item.quantity

                reservation_items.append(
                    ReservationItem(
                        reservation_id=reservation.reservation_id,
                        product_id=item.product_id,
                        quantity=item.quantity,
                    )
                )

            self._reservation_repository.create_items(
                reservation_items
            )

            response = self._build_response(
                reservation,
                reservation_items,
            )

            self._session.commit()

            return response

        except IntegrityError as exc:
            self._session.rollback()

            if getattr(exc.orig, "sqlstate", None) == "23505":
                raise ReservationConflictError(
                    f"Reservation already exists for {request.order_id}"
                ) from exc

            raise

        except Exception:
            self._session.rollback()
            raise

    def release_stock(
        self,
        reservation_id: UUID,
    ) -> ReservationResponse:
        try:
            reservation = (
                self._reservation_repository.get_by_id_for_update(
                    reservation_id
                )
            )

            if reservation is None:
                raise ReservationNotFoundError(
                    f"Reservation {reservation_id} not found"
                )

            items = self._reservation_repository.get_items(
                reservation_id
            )

            if reservation.status == "RELEASED":
                response = self._build_response(
                    reservation,
                    items,
                )

                self._session.commit()
                return response

            if reservation.status != "RESERVED":
                raise ReservationConflictError(
                    "Only reserved stock can be released"
                )

            product_ids = [
                item.product_id for item in items
            ]

            inventory_records = (
                self._inventory_repository.get_by_ids_for_update(
                    product_ids
                )
            )

            inventory_by_id = {
                record.product_id: record
                for record in inventory_records
            }

            for item in items:
                inventory = inventory_by_id[item.product_id]

                inventory.available_quantity += item.quantity
                inventory.reserved_quantity -= item.quantity

            reservation.status = "RELEASED"

            response = self._build_response(
                reservation,
                items,
            )

            self._session.commit()

            return response

        except Exception:
            self._session.rollback()
            raise