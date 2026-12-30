from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

import jwt


REPO_ROOT = Path(__file__).resolve().parents[3]

PRIVATE_KEY_PATH = REPO_ROOT / "secrets" / "jwt_private.pem"

ISSUER = "mqe-local-auth"
AUDIENCE = "mqe-services"


def generate_token(
    subject: str,
    role: str,
    scopes: list[str],
    expires_in_minutes: int = 30,
) -> str:

    now = datetime.now(timezone.utc)

    payload = {
        "sub": subject,
        "iss": ISSUER,
        "aud": AUDIENCE,
        "iat": now,
        "exp": now + timedelta(minutes=expires_in_minutes),
        "jti": str(uuid4()),
        "role": role,
        "scope": " ".join(scopes),
    }

    return jwt.encode(
        payload,
        PRIVATE_KEY_PATH.read_bytes(),
        algorithm="RS256",
    )