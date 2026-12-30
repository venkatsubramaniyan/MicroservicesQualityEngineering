from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


ProductId = Annotated[
    str,
    Field(pattern=r"^PRD-[0-9]{5}$"),
]


class OrderItemRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    product_id: ProductId
    quantity: int = Field(gt=0, le=10000)


class OrderCreateRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    items: list[OrderItemRequest] = Field(
        min_length=1,
        max_length=100,
    )

    @model_validator(mode="after")
    def validate_unique_products(self):
        product_ids = [item.product_id for item in self.items]

        if len(product_ids) != len(set(product_ids)):
            raise ValueError("Duplicate product IDs are not allowed")

        return self


class OrderItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: str
    product_name: str
    quantity: int
    unit_price: int


class OrderResponse(BaseModel):
    order_id: UUID
    reservation_id: UUID
    total_amount: int
    currency: str
    status: Literal[
        "PENDING_PAYMENT",
        "CONFIRMED",
        "CANCELLED",
    ]
    items: list[OrderItemResponse]