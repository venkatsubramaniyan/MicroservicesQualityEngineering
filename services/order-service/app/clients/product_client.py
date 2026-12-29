import httpx
from pydantic import TypeAdapter

from app.clients.exceptions import ProductNotFoundError
from app.config.endpoints import ProductEndpoints
from app.schemas.product import GetProductResponse


class ProductClient:

    def __init__(self, client: httpx.AsyncClient):
        self._client = client

    async def get_product(
        self, product_id: str
    ) -> GetProductResponse:
        endpoint = ProductEndpoints.GET_PRODUCT.format(
            product_id=product_id
        )

        response = await self._client.get(endpoint)

        if response.status_code == httpx.codes.NOT_FOUND:
            raise ProductNotFoundError(product_id)

        response.raise_for_status()

        return GetProductResponse.model_validate(response.json())

    async def get_products(
        self, product_ids: list[str]
    ) -> list[GetProductResponse]:
        response = await self._client.post(
            ProductEndpoints.GET_PRODUCTS_BATCH,
            json={"product_ids": product_ids},
        )

        response.raise_for_status()

        return TypeAdapter(
            list[GetProductResponse]
        ).validate_python(response.json())