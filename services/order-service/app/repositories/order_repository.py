from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.order_item import OrderItem


class OrderRepository:

    def __init__(self, session: Session):
        self.session = session

    def create(self, order: Order) -> Order:
        self.session.add(order)
        self.session.flush()
        return order

    def create_items(self, items: list[OrderItem]) -> None:
        self.session.add_all(items)
        self.session.flush()

    def get_by_id(
        self,
        order_id: UUID,
        customer_id: str,
    ) -> Order | None:

        statement = select(Order).where(
            Order.order_id == order_id,
            Order.customer_id == customer_id,
        )

        return self.session.scalars(statement).one_or_none()

    def get_items(self, order_id: UUID) -> list[OrderItem]:
        statement = (
            select(OrderItem)
            .where(OrderItem.order_id == order_id)
            .order_by(OrderItem.product_id)
        )

        return list(self.session.scalars(statement).all())