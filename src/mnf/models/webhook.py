"""Webhook payload model."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


from mnf.models.consultation import ConsultationData


class WebhookPayload(BaseModel):
    """Incoming webhook payload for consultation data."""

    content: ConsultationData = Field(
        description="Structured consultation data",
    )
    timestamp: Optional[datetime] = Field(
        default=None,
        description="Submission timestamp (ISO-8601). Defaults to current time if not provided.",
    )
