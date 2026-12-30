from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.config.security import (
    Principal,
    authorize,
    get_current_principal,
)
from app.schemas.product import (
    ProductBatchRequest,
    ProductCreateRequest,
    ProductId,
    ProductResponse,
)
from app.services.exceptions import (
    ProductAlreadyExistsError,
    ProductNotFoundError,
)
from app.services.product_service import ProductService


router = APIRouter(
    prefix="/api/v1/products",
    tags=["Products"],
)

DatabaseSession = Annotated[Session, Depends(get_db)]

PrincipalDependency = Annotated[
    Principal,
    Depends(get_current_principal),
]


@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_product(
    request: ProductCreateRequest,
    session: DatabaseSession,
    principal: PrincipalDependency,
) -> ProductResponse:

    authorize(
        principal,
        required_role="admin",
        required_scope="products:create",
    )

    try:
        return ProductService(session).create_product(request)

    except ProductAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.post(
    "/batch",
    response_model=list[ProductResponse],
)
def get_products(
    request: ProductBatchRequest,
    session: DatabaseSession,
    principal: PrincipalDependency,
) -> list[ProductResponse]:

    authorize(
        principal,
        required_role="service",
        required_scope="products:read",
    )

    try:
        return ProductService(session).get_products(
            request.product_ids
        )

    except ProductNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
)
def get_product(
    product_id: ProductId,
    session: DatabaseSession,
    principal: PrincipalDependency,
) -> ProductResponse:

    authorize(
        principal,
        required_role="service",
        required_scope="products:read",
    )

    try:
        return ProductService(session).get_product(product_id)

    except ProductNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc