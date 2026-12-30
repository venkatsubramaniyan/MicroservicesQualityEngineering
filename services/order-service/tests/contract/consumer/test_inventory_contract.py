from pathlib import Path
from uuid import UUID

import httpx
import pytest
from pact import Pact, match

from app.clients.inventory_client import InventoryClient
from app.schemas.order import OrderItemRequest
from tests.contract.consumer.endpoints import InventoryContractEndpoints


PACT_DIR = Path(__file__).resolve().parents[1] / "pacts"

AUTHORIZATION_HEADER = "Bearer pact-test-token"

AUTH_HEADERS = {
    "Authorization": AUTHORIZATION_HEADER,
}

ORDER_ID = UUID("11111111-1111-4111-8111-111111111111")

RESERVATION_ID = UUID("22222222-2222-4222-8222-222222222222")

UUID_REGEX = (
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{12}$"
)


@pytest.mark.test_case(
    id="CTS06",
    title="Reserve multiple products successfully",
    requirement="REQ02",
)
@pytest.mark.asyncio
async def test_reserve_stock_success():

    pact = Pact("order-service", "inventory-service")

    items = [
        {"product_id": "PRD-00101", "quantity": 2},
        {"product_id": "PRD-00102", "quantity": 3},
    ]

    expected_response = {
        "reservation_id": str(RESERVATION_ID),
        "order_id": str(ORDER_ID),
        "status": "RESERVED",
        "items": items,
    }

    (
        pact.upon_receiving("CTS06 - Reserve multiple products")
        .given(
            "Sufficient inventory exists",
            {
                "order_id": str(ORDER_ID),
                "items": items,
            },
        )
        .with_request(
            "POST",
            InventoryContractEndpoints.RESERVE_STOCK,
        )
        .with_header("Authorization", AUTHORIZATION_HEADER)
        .with_body(
            {
                "order_id": str(ORDER_ID),
                "items": items,
            },
            content_type="application/json",
        )
        .will_respond_with(201)
        .with_body(
            {
                **expected_response,
                "reservation_id": match.regex(
                    str(RESERVATION_ID),
                    regex=UUID_REGEX,
                ),
            },
            content_type="application/json",
        )
    )

    with pact.serve() as mock_server:
        async with httpx.AsyncClient(
            base_url=str(mock_server.url),
            headers=AUTH_HEADERS,
        ) as http_client:

            inventory_client = InventoryClient(http_client)

            reservation = await inventory_client.reserve_stock(
                ORDER_ID,
                [
                    OrderItemRequest(**item)
                    for item in items
                ],
            )

            assert (
                reservation.model_dump(mode="json")
                == expected_response
            )

    pact.write_file(PACT_DIR)


@pytest.mark.test_case(
    id="CTS07",
    title="Reject reservation when stock is insufficient",
    requirement="REQ02",
)
@pytest.mark.asyncio
async def test_reserve_insufficient_stock():

    pact = Pact("order-service", "inventory-service")

    items = [
        {"product_id": "PRD-00101", "quantity": 20},
    ]

    (
        pact.upon_receiving("CTS07 - Reserve insufficient stock")
        .given(
            "Insufficient inventory exists",
            {
                "order_id": str(ORDER_ID),
                "product_id": "PRD-00101",
                "available_quantity": 10,
            },
        )
        .with_request(
            "POST",
            InventoryContractEndpoints.RESERVE_STOCK,
        )
        .with_header("Authorization", AUTHORIZATION_HEADER)
        .with_body(
            {
                "order_id": str(ORDER_ID),
                "items": items,
            },
            content_type="application/json",
        )
        .will_respond_with(409)
    )

    with pact.serve() as mock_server:
        async with httpx.AsyncClient(
            base_url=str(mock_server.url),
            headers=AUTH_HEADERS,
        ) as http_client:

            inventory_client = InventoryClient(http_client)

            with pytest.raises(httpx.HTTPStatusError) as exc_info:
                await inventory_client.reserve_stock(
                    ORDER_ID,
                    [
                        OrderItemRequest(**item)
                        for item in items
                    ],
                )

            assert exc_info.value.response.status_code == 409

    pact.write_file(PACT_DIR)


@pytest.mark.test_case(
    id="CTS08",
    title="Reject reservation when inventory does not exist",
    requirement="REQ02",
)
@pytest.mark.asyncio
async def test_reserve_missing_inventory():

    pact = Pact("order-service", "inventory-service")

    items = [
        {"product_id": "PRD-99999", "quantity": 1},
    ]

    (
        pact.upon_receiving("CTS08 - Reserve nonexistent inventory")
        .given(
            "Inventory does not exist",
            {
                "order_id": str(ORDER_ID),
                "product_id": "PRD-99999",
            },
        )
        .with_request(
            "POST",
            InventoryContractEndpoints.RESERVE_STOCK,
        )
        .with_header("Authorization", AUTHORIZATION_HEADER)
        .with_body(
            {
                "order_id": str(ORDER_ID),
                "items": items,
            },
            content_type="application/json",
        )
        .will_respond_with(404)
    )

    with pact.serve() as mock_server:
        async with httpx.AsyncClient(
            base_url=str(mock_server.url),
            headers=AUTH_HEADERS,
        ) as http_client:

            inventory_client = InventoryClient(http_client)

            with pytest.raises(httpx.HTTPStatusError) as exc_info:
                await inventory_client.reserve_stock(
                    ORDER_ID,
                    [
                        OrderItemRequest(**item)
                        for item in items
                    ],
                )

            assert exc_info.value.response.status_code == 404

    pact.write_file(PACT_DIR)