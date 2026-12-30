from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.inventory import Inventory


class InventoryRepository:
    def __init__(self, session: Session):
        self._session = session

    def create(self, inventory: Inventory) -> Inventory:
        self._session.add(inventory)
        self._session.flush()
        return inventory

    def get_by_id(self, product_id: str) -> Inventory | None:
        return self._session.get(Inventory, product_id)

    def get_by_ids_for_update(
        self,
        product_ids: list[str],
    ) -> list[Inventory]:
        statement = (
            select(Inventory)
            .where(Inventory.product_id.in_(product_ids))
            .order_by(Inventory.product_id)
            .with_for_update()
        )

        return list(
            self._session.scalars(statement).all()
        )