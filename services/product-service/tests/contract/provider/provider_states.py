from sqlalchemy import delete, text

from app.config.database import SessionLocal
from app.models.product import Product


def prepare_products(products: list[dict]) -> None:
    with SessionLocal.begin() as session:
        database = session.execute(
            text("SELECT current_database()")
        ).scalar_one()

        if database != "product_test_db":
            raise RuntimeError(
                "Provider states must use the test database"
            )

        session.execute(delete(Product))

        session.add_all(
            [Product(**product) for product in products]
        )


def existing_product(parameters: dict, **kwargs) -> None:
    product_id = parameters["product_id"]

    prepare_products([
        {
            "product_id": product_id,
            "name": "Mechanical Keyboard",
            "unit_price": 300000,
            "currency": "USD",
            "is_active": False,
        }
    ])


def nonexistent_product(parameters: dict, **kwargs) -> None:
    product_id = parameters["product_id"]

    prepare_products([])


def build_products(product_ids: list[str]) -> list[dict]:
    return [
        {
            "product_id": product_id,
            "name": f"Sample Product {index}",
            "unit_price": 150000,
            "currency": "INR",
            "is_active": True,
        }
        for index, product_id in enumerate(product_ids, start=1)
    ]


def existing_batch_products(parameters: dict, **kwargs) -> None:
    product_ids = parameters["product_ids"]

    prepare_products(build_products(product_ids))


def partially_existing_products(parameters: dict, **kwargs) -> None:
    existing_product_ids = parameters["existing_product_ids"]
    missing_product_id = parameters["missing_product_id"]

    if missing_product_id in existing_product_ids:
        raise ValueError(
            "Missing product ID cannot be in the existing product list"
        )

    prepare_products(build_products(existing_product_ids))


PROVIDER_STATES = {
    "Product exists": existing_product,
    "Product does not exist": nonexistent_product,
    "Products exist": existing_batch_products,
    "Some requested products do not exist":
        partially_existing_products,
}