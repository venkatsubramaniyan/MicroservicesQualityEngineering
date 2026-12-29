from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.product import Product


class ProductRepository:

    def __init__(self, session: Session):
        self._session = session

    def create(self, product: Product) -> Product:
        self._session.add(product)
        self._session.flush()
        return product

    def get_by_id(self, product_id: str) -> Product | None:
        return self._session.get(Product, product_id)

    def get_by_ids(self, product_ids: list[str]) -> list[Product]:
        statement = select(Product).where(
            Product.product_id.in_(product_ids)
        )

        return list(self._session.scalars(statement).all())