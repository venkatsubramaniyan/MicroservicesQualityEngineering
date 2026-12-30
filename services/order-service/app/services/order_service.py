import logging
from uuid import UUID, uuid4

import httpx
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.clients.inventory_client import InventoryClient
from app.clients.product_client import ProductClient
from app.models.order import Order
from app.models.order_item import OrderItem
from app.repositories.order_repository import OrderRepository
from app.schemas.order import (
    OrderCreateRequest,
    OrderItemResponse,
    OrderResponse,
)
from app.services.exceptions import (
    DownstreamServiceError,
    InactiveProductError,
    InventoryReservationError,
    MixedCurrencyError,
    OrderNotFoundError,
    OrderPersistenceError,
    ProductUnavailableError,
)


logger = logging.getLogger(__name__)


class OrderService:

    def __init__(
        self,
        session: Session,
        product_client: ProductClient,
        inventory_client: InventoryClient,
    ):
        self.session = session
        self.repository = OrderRepository(session)
        self.product_client = product_client
        self.inventory_client = inventory_client

    def _build_response(
        self,
        order: Order,
        items: list[OrderItem],
    ) -> OrderResponse:

        return OrderResponse(
            order_id=order.order_id,
            reservation_id=order.reservation_id,
            total_amount=order.total_amount,
            currency=order.currency,
            status=order.status,
            items=[
                OrderItemResponse.model_validate(item)
                for item in items
            ],
        )

    async def create_order(
        self,
        request: OrderCreateRequest,
        customer_id: str,
    ) -> OrderResponse:

        order_id = uuid4()

        product_ids = [
            item.product_id for item in request.items
        ]

        try:
            products = await self.product_client.get_products(
                product_ids
            )

        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 404:
                raise ProductUnavailableError(
                    "One or more products do not exist"
                ) from exc

            raise DownstreamServiceError(
                "Product Service request failed"
            ) from exc

        except (httpx.RequestError, ValidationError) as exc:
            raise DownstreamServiceError(
                "Product Service communication failed"
            ) from exc

        products_by_id = {
            product.product_id: product
            for product in products
        }

        if (
            len(products) != len(product_ids)
            or set(products_by_id) != set(product_ids)
        ):
            raise DownstreamServiceError(
                "Product Service returned unexpected products"
            )

        for product in products:
            if not product.is_active:
                raise InactiveProductError(
                    f"Product {product.product_id} is inactive"
                )

        currencies = {
            product.currency for product in products
        }

        if len(currencies) != 1:
            raise MixedCurrencyError(
                "Products must use the same currency"
            )

        currency = next(iter(currencies))

        total_amount = sum(
            products_by_id[item.product_id].unit_price
            * item.quantity
            for item in request.items
        )

        try:
            reservation = (
                await self.inventory_client.reserve_stock(
                    order_id,
                    request.items,
                )
            )

        except httpx.HTTPStatusError as exc:
            if exc.response.status_code in (404, 409):
                raise InventoryReservationError(
                    "Inventory reservation rejected"
                ) from exc

            raise DownstreamServiceError(
                "Inventory Service request failed"
            ) from exc

        except (httpx.RequestError, ValidationError) as exc:
            raise DownstreamServiceError(
                "Inventory Service communication failed"
            ) from exc

        try:
            expected_items = {
                item.product_id: item.quantity
                for item in request.items
            }

            actual_items = {
                item.product_id: item.quantity
                for item in reservation.items
            }

            if (
                reservation.order_id != str(order_id)
                or reservation.status != "RESERVED"
                or actual_items != expected_items
                or len(reservation.items) != len(request.items)
            ):
                raise DownstreamServiceError(
                    "Unexpected inventory reservation response"
                )

            order = Order(
                order_id=order_id,
                customer_id=customer_id,
                reservation_id=reservation.reservation_id,
                total_amount=total_amount,
                currency=currency,
                status="PENDING_PAYMENT",
            )

            order_items = [
                OrderItem(
                    order_id=order_id,
                    product_id=item.product_id,
                    product_name=products_by_id[
                        item.product_id
                    ].name,
                    quantity=item.quantity,
                    unit_price=products_by_id[
                        item.product_id
                    ].unit_price,
                )
                for item in request.items
            ]

            self.repository.create(order)
            self.repository.create_items(order_items)

            response = self._build_response(
                order,
                order_items,
            )

        except Exception as exc:
            self.session.rollback()

            if reservation.order_id == str(order_id):
                try:
                    await self.inventory_client.release_stock(
                        reservation.reservation_id
                    )
                except Exception:
                    logger.exception(
                        "Inventory compensation failed: order_id=%s",
                        order_id,
                    )

            if isinstance(exc, DownstreamServiceError):
                raise

            raise OrderPersistenceError(
                "Order persistence failed"
            ) from exc

        try:
            self.session.commit()

        except Exception as exc:
            self.session.rollback()

            logger.exception(
                "Order commit failed; reconciliation required: "
                "order_id=%s reservation_id=%s",
                order_id,
                reservation.reservation_id,
            )

            raise OrderPersistenceError(
                "Order commit outcome requires reconciliation"
            ) from exc

        return response

    def get_order(
        self,
        order_id: UUID,
        customer_id: str,
    ) -> OrderResponse:

        order = self.repository.get_by_id(
            order_id,
            customer_id,
        )

        if order is None:
            raise OrderNotFoundError(
                f"Order {order_id} not found"
            )

        items = self.repository.get_items(order_id)

        return self._build_response(order, items)