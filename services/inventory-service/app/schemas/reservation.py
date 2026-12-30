from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.inventory import ProductId


class ReservationItemRequest(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
    )

    product_id: ProductId
    quantity: int = Field(gt=0, le=2147483647)


class ReservationCreateRequest(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
    )

    order_id: str = Field(min_length=1, max_length=36)

    items: list[ReservationItemRequest] = Field(
        min_length=1,
        max_length=100,
    )

    @model_validator(mode="after")
    def validate_unique_products(self):
        product_ids = [
            item.product_id for item in self.items
        ]

        if len(product_ids) != len(set(product_ids)):
            raise ValueError(
                "Duplicate product IDs are not allowed"
            )

        return self


class ReservationItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: str
    quantity: int


class ReservationResponse(BaseModel):
    reservation_id: UUID
    order_id: str
    status: Literal["RESERVED", "RELEASED", "CONFIRMED"]
    items: list[ReservationItemResponse]