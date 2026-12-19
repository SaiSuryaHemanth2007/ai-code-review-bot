from typing import Any, Dict

from fastapi import HTTPException

from backend.core.logger import logger
from backend.core.settings import settings
from backend.jobs.job_manager import job_manager
from backend.jobs.review_worker import review_worker
from backend.services.github_event_service import github_event_service


class WebhookService:
    """
    Handles GitHub webhook requests.
    """

    def process_webhook(
        self,
        event: str,
        payload: Dict[str, Any],
        background_tasks,
    ):
        """
        Process a GitHub webhook event.
        """

        try:

            if not github_event_service.should_review(
                event,
                payload,
            ):
                return {
                    "success": True,
                    "message": "Event ignored.",
                    "job_id": None,
                }

            repository = github_event_service.get_repository(
                payload,
            )

            if not settings.GITHUB_OWNER or not settings.GITHUB_REPOSITORY:
                raise HTTPException(status_code=503, detail="GitHub repository is not configured.")
            expected = f"{settings.GITHUB_OWNER}/{settings.GITHUB_REPOSITORY}"
            if repository.casefold() != expected.casefold():
                return {"success": True, "message": "Repository ignored.", "job_id": None}

            pull_number = (
                github_event_service.get_pull_request_number(
                    payload,
                )
            )

            job_id = job_manager.create_job(
                repository=repository,
                pull_request=pull_number,
            )

            if not job_id:
                raise RuntimeError(
                    "Failed to create review job."
                )

            background_tasks.add_task(
                review_worker.run_review,
                job_id,
                pull_number,
            )

            return {
                "success": True,
                "message": "Webhook processed successfully.",
                "job_id": job_id,
            }

        except Exception:

            logger.exception(
                "Failed to process GitHub webhook."
            )

            raise


webhook_service = WebhookService()