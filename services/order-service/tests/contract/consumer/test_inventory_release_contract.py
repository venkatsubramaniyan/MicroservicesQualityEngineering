from pathlib import Path
from uuid import UUID

import httpx
import pytest
from pact import Pact

from app.clients.inventory_client import InventoryClient
from tests.contract.consumer.endpoints import InventoryContractEndpoints

PACT_DIR = Path(__file__).resolve().parents[1] / "pacts"

AUTHORIZATION_HEADER = "Bearer pact-test-token"

AUTH_HEADERS = {
    "Authorization": AUTHORIZATION_HEADER,
}

ORDER_ID = UUID("11111111-1111-4111-8111-111111111111")

RESERVATION_ID = UUID("22222222-2222-4222-8222-222222222222")

@pytest.mark.test_case(
    id="CTS09",
    title="Release an existing reservation successfully",
    requirement="REQ02",
)
@pytest.mark.asyncio
async def test_release_stock_success():

    pact = Pact("order-service", "inventory-service")

    items = [
        {"product_id": "PRD-00101", "quantity": 2},
        {"product_id": "PRD-00102", "quantity": 3},
    ]

    expected_response = {
        "reservation_id": str(RESERVATION_ID),
        "order_id": str(ORDER_ID),
        "status": "RELEASED",
        "items": items,
    }

    endpoint = InventoryContractEndpoints.RELEASE_STOCK.format(
        reservation_id=RESERVATION_ID
    )

    (
        pact.upon_receiving("CTS09 - Release existing reservation")
        .given(
            "Active reservation exists",
            {
                "reservation_id": str(RESERVATION_ID),
                "order_id": str(ORDER_ID),
                "items": items,
            },
        )
        .with_request("POST", endpoint)
        .with_header("Authorization", AUTHORIZATION_HEADER)
        .will_respond_with(200)
        .with_body(
            expected_response,
            content_type="application/json",
        )
    )

    with pact.serve() as mock_server:
        async with httpx.AsyncClient(
            base_url=str(mock_server.url),
            headers=AUTH_HEADERS,
        ) as http_client:

            inventory_client = InventoryClient(http_client)

            reservation = await inventory_client.release_stock(
                RESERVATION_ID
            )

            assert (
                reservation.model_dump(mode="json")
                == expected_response
            )

    pact.write_file(PACT_DIR)

@pytest.mark.test_case(
    id="CTS10",
    title="Handle release of a nonexistent reservation",
    requirement="REQ02",
)
@pytest.mark.asyncio
async def test_release_nonexistent_reservation():

    pact = Pact("order-service", "inventory-service")

    endpoint = InventoryContractEndpoints.RELEASE_STOCK.format(
        reservation_id=RESERVATION_ID
    )

    (
        pact.upon_receiving("CTS10 - Release nonexistent reservation")
        .given(
            "Reservation does not exist",
            {"reservation_id": str(RESERVATION_ID)},
        )
        .with_request("POST", endpoint)
        .with_header("Authorization", AUTHORIZATION_HEADER)
        .will_respond_with(404)
    )

    with pact.serve() as mock_server:
        async with httpx.AsyncClient(
            base_url=str(mock_server.url),
            headers=AUTH_HEADERS,
        ) as http_client:

            inventory_client = InventoryClient(http_client)

            with pytest.raises(httpx.HTTPStatusError) as exc_info:
                await inventory_client.release_stock(
                    RESERVATION_ID
                )

            assert exc_info.value.response.status_code == 404

    pact.write_file(PACT_DIR)