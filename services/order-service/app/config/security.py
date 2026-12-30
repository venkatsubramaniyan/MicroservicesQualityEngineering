from pathlib import Path
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel


REPO_ROOT = Path(__file__).resolve().parents[4]

PUBLIC_KEY_PATH = REPO_ROOT / "secrets" / "jwt_public.pem"

ISSUER = "mqe-local-auth"
AUDIENCE = "mqe-services"

bearer_scheme = HTTPBearer(auto_error=False)


class Principal(BaseModel):
    subject: str
    role: str
    scopes: set[str]


def authenticate(
    credentials: HTTPAuthorizationCredentials | None,
) -> Principal:

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Missing or invalid access token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized

    try:
        payload = jwt.decode(
            credentials.credentials,
            PUBLIC_KEY_PATH.read_bytes(),
            algorithms=["RS256"],
            issuer=ISSUER,
            audience=AUDIENCE,
            options={
                "require": [
                    "sub", "iss", "aud", "iat",
                    "exp", "jti", "role", "scope",
                ]
            },
        )

        if not isinstance(payload["role"], str):
            raise unauthorized

        if not isinstance(payload["scope"], str):
            raise unauthorized

        return Principal(
            subject=payload["sub"],
            role=payload["role"],
            scopes=set(payload["scope"].split()),
        )

    except jwt.InvalidTokenError as exc:
        raise unauthorized from exc

def authorize(
    principal: Principal,
    required_role: str,
    required_scope: str,
) -> None:

    if (
        principal.role != required_role
        or required_scope not in principal.scopes
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions",
        )
def get_current_principal(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
) -> Principal:

    return authenticate(credentials)