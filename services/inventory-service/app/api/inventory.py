from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.config.security import (
    Principal,
    authorize,
    get_current_principal,
)
from app.schemas.inventory import (
    InventoryCreateRequest,
    InventoryResponse,
    ProductId,
)
from app.services.exceptions import (
    InventoryAlreadyExistsError,
    InventoryNotFoundError,
)
from app.services.inventory_service import InventoryService


router = APIRouter(
    prefix="/api/v1/inventory",
    tags=["Inventory"],
)

DatabaseSession = Annotated[Session, Depends(get_db)]

PrincipalDependency = Annotated[
    Principal,
    Depends(get_current_principal),
]


@router.post(
    "",
    response_model=InventoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_inventory(
    request: InventoryCreateRequest,
    db: DatabaseSession,
    principal: PrincipalDependency,
) -> InventoryResponse:

    authorize(
        principal,
        required_role="admin",
        required_scope="inventory:create",
    )

    service = InventoryService(db)

    try:
        return service.create_inventory(request)

    except InventoryAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.get(
    "/{product_id}",
    response_model=InventoryResponse,
)
def get_inventory(
    product_id: ProductId,
    db: DatabaseSession,
    principal: PrincipalDependency,
) -> InventoryResponse:

    authorize(
        principal,
        required_role="service",
        required_scope="inventory:read",
    )

    service = InventoryService(db)

    try:
        return service.get_inventory(product_id)

    except InventoryNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc