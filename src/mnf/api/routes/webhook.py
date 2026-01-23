"""Webhook endpoint for receiving consultation data."""

import logging
from datetime import datetime, timezone
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from mnf.api.dependencies import verify_auth_token
from mnf.config import Settings, get_settings
from mnf.models.webhook import WebhookPayload
from mnf.workflow.graph import create_workflow

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["webhook"])


class WebhookResponse(BaseModel):
    """Response model for webhook endpoint."""

    status: str
    page_url: Optional[str] = None
    message: Optional[str] = None


@router.post(
    "/webhook/consultation",
    response_model=WebhookResponse,
    status_code=status.HTTP_200_OK,
)
async def process_consultation_webhook(
    payload: WebhookPayload,
    _token: Annotated[str, Depends(verify_auth_token)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> WebhookResponse:
    """
    Process incoming consultation data webhook.

    Receives structured consultation text, parses it,
    and creates a formatted Notion page.

    Args:
        payload: Webhook payload with content and optional timestamp
        _token: Verified auth token (unused but required for auth)
        settings: Application settings

    Returns:
        WebhookResponse with status and page URL on success
    """
    logger.info("Received consultation webhook")

    # Set timestamp to now if not provided
    timestamp = payload.timestamp or datetime.now(timezone.utc)

    # Directly use NotionService since data is already structured
    # (Bypassing LangGraph workflow as it was designed for text parsing)
    from mnf.services.notion import NotionService
    
    try:
        notion_service = NotionService(settings)
        page_url = await notion_service.create_consultation_page(payload.content)

        logger.info(f"Successfully created page: {page_url}")

        return WebhookResponse(
            status="success",
            page_url=page_url,
            message="Consultation data processed and saved to Notion",
        )

        # Check for errors
        if result.get("error"):
            logger.error(f"Workflow error: {result['error']}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result["error"],
            )

        page_url = result.get("page_url")
        if not page_url:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create Notion page",
            )

        logger.info(f"Successfully created page: {page_url}")

        return WebhookResponse(
            status="success",
            page_url=page_url,
            message="Consultation data processed and saved to Notion",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Unexpected error processing webhook: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {e}",
        )
