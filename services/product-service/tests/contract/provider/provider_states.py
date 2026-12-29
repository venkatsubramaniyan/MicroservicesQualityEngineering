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


def existing_product(**kwargs) -> None:
    prepare_products([
        {
            "product_id": "PRD-00101",
            "name": "Wireless Keyboard",
            "unit_price": 250000,
            "currency": "INR",
            "is_active": True,
        }
    ])


def nonexistent_product(**kwargs) -> None:
    prepare_products([])


def existing_batch_products(**kwargs) -> None:
    prepare_products([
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
    ])


PROVIDER_STATES = {
    "Product PRD-00101 exists": existing_product,
    "Product PRD-99999 does not exist": nonexistent_product,
    "Products PRD-00101, PRD-00102 and PRD-00103 exist":
        existing_batch_products,
}