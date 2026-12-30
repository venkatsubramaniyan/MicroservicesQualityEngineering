from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.config.security import (
    Principal,
    authorize,
    get_current_principal,
)
from app.schemas.reservation import (
    ReservationCreateRequest,
    ReservationResponse,
)
from app.services.exceptions import (
    InsufficientStockError,
    InventoryNotFoundError,
    ReservationConflictError,
    ReservationNotFoundError,
)
from app.services.reservation_service import ReservationService


router = APIRouter(
    prefix="/api/v1/inventory/reservations",
    tags=["Reservations"],
)

DatabaseSession = Annotated[Session, Depends(get_db)]

PrincipalDependency = Annotated[
    Principal,
    Depends(get_current_principal),
]


@router.post(
    "",
    response_model=ReservationResponse,
    status_code=status.HTTP_201_CREATED,
)
def reserve_stock(
    request: ReservationCreateRequest,
    db: DatabaseSession,
    principal: PrincipalDependency,
) -> ReservationResponse:

    authorize(
        principal,
        required_role="service",
        required_scope="inventory:reserve",
    )

    service = ReservationService(db)

    try:
        return service.reserve_stock(request)

    except InventoryNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except (
        InsufficientStockError,
        ReservationConflictError,
    ) as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.post(
    "/{reservation_id}/release",
    response_model=ReservationResponse,
)
def release_stock(
    reservation_id: UUID,
    db: DatabaseSession,
    principal: PrincipalDependency,
) -> ReservationResponse:

    authorize(
        principal,
        required_role="service",
        required_scope="inventory:release",
    )

    service = ReservationService(db)

    try:
        return service.release_stock(reservation_id)

    except ReservationNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except ReservationConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc