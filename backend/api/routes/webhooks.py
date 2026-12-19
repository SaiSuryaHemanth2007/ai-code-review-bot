from fastapi import (
    APIRouter,
    BackgroundTasks,
    HTTPException,
    Request,
)

from backend.core.logger import logger
from backend.core.webhook_security import webhook_security
from backend.schemas.webhook_status import WebhookStatus
from backend.services.webhook_service import webhook_service

router = APIRouter()


@router.post(
    "/webhooks/github",
    response_model=WebhookStatus,
    summary="GitHub Webhook",
)
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
) -> WebhookStatus:
    """
    Receive GitHub webhook events.
    """

    try:

        # Every delivery must be authenticated, including in debug mode.
        await webhook_security.verify_signature(request)

        # Parse GitHub payload
        try:
            payload = await request.json()

        except Exception:
            raise HTTPException(
                status_code=400,
                detail="Invalid or empty JSON payload.",
            )

        if not isinstance(payload, dict):
            raise HTTPException(status_code=400, detail="Invalid or empty JSON payload.")

        # Get GitHub event header
        event = request.headers.get(
            "X-GitHub-Event"
        )

        if not event:
            raise HTTPException(
                status_code=400,
                detail="Missing GitHub event header.",
            )

        result = webhook_service.process_webhook(
            event=event,
            payload=payload,
            background_tasks=background_tasks,
        )

        return WebhookStatus(
            **result
        )

    except HTTPException:
        raise

    except Exception:

        logger.exception(
            "Failed to process GitHub webhook."
        )

        raise HTTPException(
            status_code=500,
            detail="Webhook processing failed.",
        )