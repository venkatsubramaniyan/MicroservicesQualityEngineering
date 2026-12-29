from pathlib import Path

import httpx
import pytest
from pact import Pact

from app.clients.exceptions import ProductNotFoundError
from app.clients.product_client import ProductClient
from tests.contract.consumer.endpoints import ProductContractEndpoints


PACT_DIR = Path(__file__).resolve().parents[1] / "pacts"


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
        .given(f"Product {product_id} exists")
        .with_request("GET", endpoint)
        .will_respond_with(200)
        .with_body(expected_product, content_type="application/json")
    )

    with pact.serve() as mock_server:
        async with httpx.AsyncClient(
            base_url=str(mock_server.url)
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
        .given(f"Product {product_id} does not exist")
        .with_request("GET", endpoint)
        .will_respond_with(404)
    )

    with pact.serve() as mock_server:
        async with httpx.AsyncClient(
            base_url=str(mock_server.url)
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
            "product_id": "PRD-00101",
            "name": "Wireless Keyboard",
            "unit_price": 250000,
            "currency": "INR",
            "is_active": True,
        },
        {
            "product_id": "PRD-00102",
            "name": "Wireless Mouse",
            "unit_price": 150000,
            "currency": "INR",
            "is_active": True,
        },
        {
            "product_id": "PRD-00103",
            "name": "USB-C Hub",
            "unit_price": 350000,
            "currency": "INR",
            "is_active": True,
        },
    ]

    (
        pact.upon_receiving("CTS03 - Retrieve multiple products")
        .given("Products PRD-00101, PRD-00102 and PRD-00103 exist")
        .with_request(
            "POST",
            ProductContractEndpoints.GET_PRODUCTS_BATCH,
        )
        .with_body(
            {"product_ids": product_ids},
            content_type="application/json",
        )
        .will_respond_with(200)
        .with_body(
            expected_products,
            content_type="application/json",
        )
    )

    with pact.serve() as mock_server:
        async with httpx.AsyncClient(
            base_url=str(mock_server.url)
        ) as http_client:
            product_client = ProductClient(http_client)
            products = await product_client.get_products(product_ids)

            assert [
                product.model_dump() for product in products
            ] == expected_products

    pact.write_file(PACT_DIR)