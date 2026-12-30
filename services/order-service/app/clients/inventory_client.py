from uuid import UUID

import httpx

from app.config.endpoints import InventoryEndpoints
from app.schemas.inventory import ReservationResponse
from app.schemas.order import OrderItemRequest


class InventoryClient:

    def __init__(self, client: httpx.AsyncClient):
        self.client = client

    async def reserve_stock(
        self,
        order_id: UUID,
        items: list[OrderItemRequest],
    ) -> ReservationResponse:

        response = await self.client.post(
            InventoryEndpoints.RESERVE_STOCK,
            json={
                "order_id": str(order_id),
                "items": [
                    item.model_dump(mode="json")
                    for item in items
                ],
            },
        )

        response.raise_for_status()

        return ReservationResponse.model_validate_json(
            response.content
        )

    async def release_stock(
        self,
        reservation_id: UUID,
    ) -> ReservationResponse:

        endpoint = InventoryEndpoints.RELEASE_STOCK.format(
            reservation_id=reservation_id
        )

        response = await self.client.post(endpoint)

        response.raise_for_status()

        return ReservationResponse.model_validate_json(
            response.content
        )