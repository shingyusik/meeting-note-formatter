"""Webhook payload model."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class WebhookPayload(BaseModel):
    """Incoming webhook payload for consultation data."""

    content: str = Field(
        description="Raw consultation text in structured format",
        min_length=1,
    )
    timestamp: Optional[datetime] = Field(
        default=None,
        description="Submission timestamp (ISO-8601). Defaults to current time if not provided.",
    )
