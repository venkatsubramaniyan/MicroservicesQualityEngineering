from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


ProductId = Annotated[
    str,
    Field(pattern=r"^PRD-[0-9]{5}$"),
]


class InventoryCreateRequest(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
    )

    product_id: ProductId
    quantity: int = Field(ge=0, le=2147483647)


class InventoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: str
    available_quantity: int
    reserved_quantity: int