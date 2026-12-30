from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ReservationItemResponse(BaseModel):
    model_config = ConfigDict(strict=True)

    product_id: str
    quantity: int


class ReservationResponse(BaseModel):
    model_config = ConfigDict(strict=True)

    reservation_id: UUID
    order_id: str
    status: Literal[
        "RESERVED",
        "RELEASED",
        "CONFIRMED",
    ]
    items: list[ReservationItemResponse]