"""Webhook payload model."""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class WebhookPayload(BaseModel):
    """Incoming webhook payload from external services."""

    source: Literal["Zoom", "Phone", "Manual"] = Field(description="Source of the meeting notes")
    content: str = Field(
        description="Raw meeting summary text",
        min_length=1,
    )
    timestamp: Optional[datetime] = Field(
        default=None,
        description="Meeting timestamp (ISO-8601). Defaults to current time if not provided.",
    )
