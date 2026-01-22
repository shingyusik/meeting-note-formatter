"""Parse node - LLM-based meeting text extraction."""

import logging

from mnf.models.meeting import MeetingData
from mnf.services.llm import LLMService
from mnf.workflow.state import WorkflowState

logger = logging.getLogger(__name__)


async def parse_node(state: WorkflowState, llm_service: LLMService) -> dict:
    """
    Parse raw meeting text into structured MeetingData.

    On failure, creates fallback MeetingData with "[Parsing Failed]" title.

    Args:
        state: Current workflow state
        llm_service: LLM service instance

    Returns:
        Dict with meeting_data (and optionally parse_error)
    """
    content = state["content"]

    try:
        meeting_data = await llm_service.parse_meeting_text(content)
        logger.info(f"Successfully parsed meeting: {meeting_data.title}")
        return {"meeting_data": meeting_data, "parse_error": None}

    except Exception as e:
        logger.warning(f"Parsing failed, using fallback: {e}")

        # Fallback: Create basic MeetingData with original content as summary
        fallback_data = MeetingData(
            title="[Parsing Failed] 회의록",
            participants=[],
            summary=["원본 텍스트를 파싱하지 못했습니다. 아래 원본 텍스트를 확인해주세요."],
            action_items=[],
            tags=["Parsing Failed"],
        )

        return {"meeting_data": fallback_data, "parse_error": str(e)}
