"""Workflow state definition for LangGraph."""

from datetime import datetime
from typing import Literal, Optional, TypedDict, Union

from mnf.models.consultation import ConsultationData
from mnf.models.meeting import MeetingData


class WorkflowState(TypedDict, total=False):
    """State that flows through the LangGraph workflow."""

    # Input fields (from webhook)
    content: str
    timestamp: datetime

    # Processing fields - supports both consultation and meeting data
    consultation_data: Optional[ConsultationData]
    meeting_data: Optional[MeetingData]  # Legacy - for LLM-based parsing
    parse_error: Optional[str]

    # Output fields
    page_url: Optional[str]
    error: Optional[str]
