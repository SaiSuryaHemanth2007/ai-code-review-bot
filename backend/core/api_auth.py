"""Single-maintainer API authentication; health and signed webhooks are separate."""

import hmac

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from backend.core.settings import settings

bearer = HTTPBearer(auto_error=False)


def require_api_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> None:
    """Fail closed until the operator configures an API token."""
    expected = settings.REVIEW_API_TOKEN
    if not expected:
        raise HTTPException(status_code=503, detail="Review API authentication is not configured.")
    if (
        credentials is None
        or not hmac.compare_digest(credentials.credentials.encode("utf-8"), expected.encode("utf-8"))
    ):
        raise HTTPException(status_code=401, detail="Authentication required.", headers={"WWW-Authenticate": "Bearer"})
