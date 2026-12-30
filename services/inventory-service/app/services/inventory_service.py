from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.inventory import Inventory
from app.repositories.inventory_repository import InventoryRepository
from app.schemas.inventory import (
    InventoryCreateRequest,
    InventoryResponse,
)
from app.services.exceptions import (
    InventoryAlreadyExistsError,
    InventoryNotFoundError,
)


class InventoryService:
    def __init__(self, session: Session):
        self._session = session
        self._repository = InventoryRepository(session)

    def create_inventory(
        self,
        request: InventoryCreateRequest,
    ) -> InventoryResponse:
        inventory = Inventory(
            product_id=request.product_id,
            available_quantity=request.quantity,
            reserved_quantity=0,
        )

        try:
            self._repository.create(inventory)

            response = InventoryResponse.model_validate(
                inventory
            )

            self._session.commit()

            return response

        except IntegrityError as exc:
            self._session.rollback()

            if getattr(exc.orig, "sqlstate", None) == "23505":
                raise InventoryAlreadyExistsError(
                    request.product_id
                ) from exc

            raise

        except Exception:
            self._session.rollback()
            raise

    def get_inventory(
        self,
        product_id: str,
    ) -> InventoryResponse:
        inventory = self._repository.get_by_id(product_id)

        if inventory is None:
            raise InventoryNotFoundError(product_id)

        return InventoryResponse.model_validate(inventory)