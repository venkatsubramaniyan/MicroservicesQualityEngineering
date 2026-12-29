from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.product import Product
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreateRequest, ProductResponse
from app.services.exceptions import (
    ProductAlreadyExistsError,
    ProductNotFoundError,
)


class ProductService:

    def __init__(self, session: Session):
        self._session = session
        self._repository = ProductRepository(session)

    def create_product(
        self, request: ProductCreateRequest
    ) -> ProductResponse:
        product = Product(**request.model_dump())

        try:
            self._repository.create(product)
            result = ProductResponse.model_validate(product)
            self._session.commit()
        except IntegrityError as exc:
            self._session.rollback()

            if getattr(exc.orig, "sqlstate", None) == "23505":
                raise ProductAlreadyExistsError(
                    request.product_id
                ) from exc

            raise
        except Exception:
            self._session.rollback()
            raise

        return result

    def get_product(self, product_id: str) -> ProductResponse:
        product = self._repository.get_by_id(product_id)

        if product is None:
            raise ProductNotFoundError(product_id)

        return ProductResponse.model_validate(product)

    def get_products(
        self, product_ids: list[str]
    ) -> list[ProductResponse]:
        products = self._repository.get_by_ids(product_ids)

        products_by_id = {
            product.product_id: product
            for product in products
        }

        for product_id in product_ids:
            if product_id not in products_by_id:
                raise ProductNotFoundError(product_id)

        return [
            ProductResponse.model_validate(products_by_id[product_id])
            for product_id in product_ids
        ]