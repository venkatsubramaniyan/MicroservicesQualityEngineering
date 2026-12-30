from uuid import UUID

from sqlalchemy import delete, text

from app.config.database import SessionLocal
from app.models.inventory import Inventory
from app.models.reservation import Reservation
from app.models.reservation_item import ReservationItem


def reset_inventory(session):

    database = session.execute(
        text("SELECT current_database()")
    ).scalar_one()

    if database != "inventory_test_db":
        raise RuntimeError(
            "Provider states must use the inventory test database"
        )

    session.execute(delete(ReservationItem))
    session.execute(delete(Reservation))
    session.execute(delete(Inventory))


def sufficient_inventory(parameters: dict, **kwargs):

    with SessionLocal.begin() as session:
        reset_inventory(session)

        session.add_all([
            Inventory(
                product_id=item["product_id"],
                available_quantity=item["quantity"] + 100,
                reserved_quantity=0,
            )
            for item in parameters["items"]
        ])


def insufficient_inventory(parameters: dict, **kwargs):

    with SessionLocal.begin() as session:
        reset_inventory(session)

        session.add(
            Inventory(
                product_id=parameters["product_id"],
                available_quantity=parameters["available_quantity"],
                reserved_quantity=0,
            )
        )


def nonexistent_inventory(parameters: dict, **kwargs):

    with SessionLocal.begin() as session:
        reset_inventory(session)


def active_reservation(parameters: dict, **kwargs):

    reservation_id = UUID(parameters["reservation_id"])
    order_id = parameters["order_id"]
    items = parameters["items"]

    with SessionLocal.begin() as session:
        reset_inventory(session)

        session.add_all([
            Inventory(
                product_id=item["product_id"],
                available_quantity=100,
                reserved_quantity=item["quantity"],
            )
            for item in items
        ])

        session.add(
            Reservation(
                reservation_id=reservation_id,
                order_id=order_id,
                status="RESERVED",
            )
        )

        session.flush()

        session.add_all([
            ReservationItem(
                reservation_id=reservation_id,
                product_id=item["product_id"],
                quantity=item["quantity"],
            )
            for item in items
        ])


def nonexistent_reservation(parameters: dict, **kwargs):

    with SessionLocal.begin() as session:
        reset_inventory(session)


PROVIDER_STATES = {
    "Sufficient inventory exists": sufficient_inventory,
    "Insufficient inventory exists": insufficient_inventory,
    "Inventory does not exist": nonexistent_inventory,
    "Active reservation exists": active_reservation,
    "Reservation does not exist": nonexistent_reservation,
}