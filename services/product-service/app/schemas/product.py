from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


ProductId = Annotated[str, Field(pattern=r"^PRD-[0-9]{5}$")]


class ProductCreateRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    product_id: ProductId
    name: str = Field(min_length=1, max_length=255)
    unit_price: int = Field(ge=0, le=2147483647)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    is_active: bool = True


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: str
    name: str
    unit_price: int
    currency: str
    is_active: bool


class ProductBatchRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    product_ids: list[ProductId] = Field(
        min_length=1,
        max_length=100,
    )