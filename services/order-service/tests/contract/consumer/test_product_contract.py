from pathlib import Path

import httpx
import pytest
from pact import Pact, match

from app.clients.exceptions import ProductNotFoundError
from app.clients.product_client import ProductClient
from tests.contract.consumer.endpoints import ProductContractEndpoints


PACT_DIR = Path(__file__).resolve().parents[1] / "pacts"

AUTHORIZATION_HEADER = "Bearer pact-test-token"

AUTH_HEADERS = {
    "Authorization": AUTHORIZATION_HEADER,
}


def product_response_matchers(product: dict) -> dict:
    return {
        "product_id": product["product_id"],
        "name": match.string(product["name"]),
        "unit_price": match.integer(product["unit_price"]),
        "currency": match.regex(
            product["currency"],
            regex=r"^[A-Z]{3}$",
        ),
        "is_active": match.boolean(product["is_active"]),
    }


@pytest.mark.test_case(
    id="CTS01",
    title="Retrieve an existing product successfully",
    requirement="REQ02",
)
@pytest.mark.asyncio
async def test_get_existing_product():
    pact = Pact("order-service", "product-service")
    product_id = "PRD-00101"

    expected_product = {
        "product_id": product_id,
        "name": "Wireless Keyboard",
        "unit_price": 250000,
        "currency": "INR",
        "is_active": True,
    }

    endpoint = ProductContractEndpoints.GET_PRODUCT.format(
        product_id=product_id
    )

    (
        pact.upon_receiving("CTS01 - Retrieve an existing product")
        .given("Product exists", {"product_id": product_id})
        .with_request("GET", endpoint)
        .with_header("Authorization", AUTHORIZATION_HEADER)
        .will_respond_with(200)
        .with_body(
            product_response_matchers(expected_product),
            content_type="application/json",
        )
    )

    with pact.serve() as mock_server:
        async with httpx.AsyncClient(
            base_url=str(mock_server.url),
            headers=AUTH_HEADERS,
        ) as http_client:
            product_client = ProductClient(http_client)
            product = await product_client.get_product(product_id)

            assert product.model_dump() == expected_product

    pact.write_file(PACT_DIR)


@pytest.mark.test_case(
    id="CTS02",
    title="Handle a nonexistent product",
    requirement="REQ02",
)
@pytest.mark.asyncio
async def test_get_nonexistent_product():
    pact = Pact("order-service", "product-service")
    product_id = "PRD-99999"

    endpoint = ProductContractEndpoints.GET_PRODUCT.format(
        product_id=product_id
    )

    (
        pact.upon_receiving("CTS02 - Retrieve a nonexistent product")
        .given(
            "Product does not exist",
            {"product_id": product_id},
        )
        .with_request("GET", endpoint)
        .with_header("Authorization", AUTHORIZATION_HEADER)
        .will_respond_with(404)
    )

    with pact.serve() as mock_server:
        async with httpx.AsyncClient(
            base_url=str(mock_server.url),
            headers=AUTH_HEADERS,
        ) as http_client:
            product_client = ProductClient(http_client)

            with pytest.raises(ProductNotFoundError) as exc_info:
                await product_client.get_product(product_id)

            assert exc_info.value.product_id == product_id

    pact.write_file(PACT_DIR)


@pytest.mark.test_case(
    id="CTS03",
    title="Retrieve multiple products through batch endpoint",
    requirement="REQ02",
)
@pytest.mark.asyncio
async def test_get_products_batch():
    pact = Pact("order-service", "product-service")

    product_ids = [
        "PRD-00101",
        "PRD-00102",
        "PRD-00103",
    ]

    expected_products = [
        {
            "product_id": product_ids[0],
            "name": "Wireless Keyboard",
            "unit_price": 250000,
            "currency": "INR",
            "is_active": True,
        },
        {
            "product_id": product_ids[1],
            "name": "Wireless Mouse",
            "unit_price": 150000,
            "currency": "INR",
            "is_active": True,
        },
        {
            "product_id": product_ids[2],
            "name": "USB-C Hub",
            "unit_price": 350000,
            "currency": "INR",
            "is_active": True,
        },
    ]

    response_matchers = [
        product_response_matchers(product)
        for product in expected_products
    ]

    (
        pact.upon_receiving("CTS03 - Retrieve multiple products")
        .given(
            "Products exist",
            {"product_ids": product_ids},
        )
        .with_request(
            "POST",
            ProductContractEndpoints.GET_PRODUCTS_BATCH,
        )
        .with_header("Authorization", AUTHORIZATION_HEADER)
        .with_body(
            {"product_ids": product_ids},
            content_type="application/json",
        )
        .will_respond_with(200)
        .with_body(
            response_matchers,
            content_type="application/json",
        )
    )

    with pact.serve() as mock_server:
        async with httpx.AsyncClient(
            base_url=str(mock_server.url),
            headers=AUTH_HEADERS,
        ) as http_client:
            product_client = ProductClient(http_client)
            products = await product_client.get_products(product_ids)

            assert [
                product.model_dump() for product in products
            ] == expected_products

    pact.write_file(PACT_DIR)


@pytest.mark.test_case(
    id="CTS04",
    title="Reject batch retrieval when a product does not exist",
    requirement="REQ02",
)
@pytest.mark.asyncio
async def test_get_products_batch_with_missing_product():
    pact = Pact("order-service", "product-service")

    existing_product_ids = [
        "PRD-00101",
        "PRD-00102",
    ]

    missing_product_id = "PRD-99999"

    product_ids = [
        *existing_product_ids,
        missing_product_id,
    ]

    (
        pact.upon_receiving(
            "CTS04 - Retrieve a batch containing a nonexistent product"
        )
        .given(
            "Some requested products do not exist",
            {
                "existing_product_ids": existing_product_ids,
                "missing_product_id": missing_product_id,
            },
        )
        .with_request(
            "POST",
            ProductContractEndpoints.GET_PRODUCTS_BATCH,
        )
        .with_header("Authorization", AUTHORIZATION_HEADER)
        .with_body(
            {"product_ids": product_ids},
            content_type="application/json",
        )
        .will_respond_with(404)
    )

    with pact.serve() as mock_server:
        async with httpx.AsyncClient(
            base_url=str(mock_server.url),
            headers=AUTH_HEADERS,
        ) as http_client:
            product_client = ProductClient(http_client)

            with pytest.raises(httpx.HTTPStatusError) as exc_info:
                await product_client.get_products(product_ids)

            assert exc_info.value.response.status_code == 404

    pact.write_file(PACT_DIR)


@pytest.mark.test_case(
    id="CTS05",
    title="Reject batch retrieval with an empty product list",
    requirement="REQ02",
)
@pytest.mark.asyncio
async def test_get_products_batch_with_empty_list():
    pact = Pact("order-service", "product-service")

    product_ids: list[str] = []

    (
        pact.upon_receiving(
            "CTS05 - Retrieve products with an empty product list"
        )
        .with_request(
            "POST",
            ProductContractEndpoints.GET_PRODUCTS_BATCH,
        )
        .with_header("Authorization", AUTHORIZATION_HEADER)
        .with_body(
            {"product_ids": product_ids},
            content_type="application/json",
        )
        .will_respond_with(422)
    )

    with pact.serve() as mock_server:
        async with httpx.AsyncClient(
            base_url=str(mock_server.url),
            headers=AUTH_HEADERS,
        ) as http_client:
            product_client = ProductClient(http_client)

            with pytest.raises(httpx.HTTPStatusError) as exc_info:
                await product_client.get_products(product_ids)

            assert exc_info.value.response.status_code == 422

    pact.write_file(PACT_DIR)