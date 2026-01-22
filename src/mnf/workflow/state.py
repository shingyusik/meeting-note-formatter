"""Workflow state definition for LangGraph."""

from datetime import datetime
from typing import Literal, Optional, TypedDict

from mnf.models.meeting import MeetingData


class WorkflowState(TypedDict, total=False):
    """State that flows through the LangGraph workflow."""

    # Input fields (from webhook)
    source: Literal["Zoom", "Phone", "Manual"]
    content: str
    timestamp: datetime

    # Processing fields
    meeting_data: Optional[MeetingData]
    parse_error: Optional[str]

    # Output fields
    page_url: Optional[str]
    error: Optional[str]
