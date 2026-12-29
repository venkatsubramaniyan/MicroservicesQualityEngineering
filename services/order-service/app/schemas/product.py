from pydantic import BaseModel, ConfigDict, Field


class GetProductResponse(BaseModel):
    model_config = ConfigDict(strict=True)

    product_id: str
    name: str
    unit_price: int = Field(ge=0)
    currency: str
    is_active: bool