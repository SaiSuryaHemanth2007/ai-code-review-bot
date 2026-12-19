"""
GitHub webhook security verification.
"""

import hashlib
import hmac

from fastapi import HTTPException, Request

from backend.core.settings import settings


class WebhookSecurity:
    """
    Handles GitHub webhook signature verification.
    """

    @staticmethod
    async def verify_signature(request: Request) -> bool:
        """
        Verify the GitHub webhook signature.
        """

        # Ensure the webhook secret is configured
        if not settings.GITHUB_WEBHOOK_SECRET:
            raise HTTPException(
                status_code=503,
                detail="GITHUB_WEBHOOK_SECRET is not configured.",
            )

        signature = request.headers.get(
            "X-Hub-Signature-256"
        )

        if signature is None:
            raise HTTPException(
                status_code=401,
                detail="Missing GitHub webhook signature.",
            )

        payload = await request.body()

        expected_signature = (
            "sha256="
            + hmac.new(
                settings.GITHUB_WEBHOOK_SECRET.encode("utf-8"),
                payload,
                hashlib.sha256,
            ).hexdigest()
        )

        if not hmac.compare_digest(
            signature.encode("utf-8"),
            expected_signature.encode("utf-8"),
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid GitHub webhook signature.",
            )

        return True


webhook_security = WebhookSecurity()