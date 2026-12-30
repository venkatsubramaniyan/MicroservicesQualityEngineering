from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_order_service
from app.config.security import (
    Principal,
    authorize,
    get_current_principal,
)
from app.schemas.order import OrderCreateRequest, OrderResponse
from app.services.exceptions import (
    DownstreamServiceError,
    InactiveProductError,
    InventoryReservationError,
    MixedCurrencyError,
    OrderNotFoundError,
    OrderPersistenceError,
    ProductUnavailableError,
)
from app.services.order_service import OrderService


router = APIRouter(
    prefix="/api/v1/orders",
    tags=["Orders"],
)

OrderServiceDependency = Annotated[
    OrderService,
    Depends(get_order_service),
]

PrincipalDependency = Annotated[
    Principal,
    Depends(get_current_principal),
]


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_order(
    request: OrderCreateRequest,
    principal: PrincipalDependency,
    service: OrderServiceDependency,
):
    authorize(
        principal,
        required_role="customer",
        required_scope="orders:create",
    )

    try:
        return await service.create_order(
            request,
            customer_id=principal.subject,
        )

    except ProductUnavailableError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except (InactiveProductError, InventoryReservationError) as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

    except MixedCurrencyError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except DownstreamServiceError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc),
        ) from exc

    except OrderPersistenceError as exc:
        raise HTTPException(
            status_code=500,
            detail="Order persistence failed",
        ) from exc


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
)
async def get_order(
    order_id: UUID,
    principal: PrincipalDependency,
    service: OrderServiceDependency,
):
    authorize(
        principal,
        required_role="customer",
        required_scope="orders:read",
    )

    try:
        return service.get_order(
            order_id,
            customer_id=principal.subject,
        )

    except OrderNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc