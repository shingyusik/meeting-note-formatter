"""Parse node - Text parsing for consultation data."""

import logging
from typing import Optional

from mnf.models.consultation import ConsultationData
from mnf.models.meeting import MeetingData
from mnf.services.llm import LLMService
from mnf.services.parser import ParserService
from mnf.workflow.state import WorkflowState

logger = logging.getLogger(__name__)


async def parse_node(
    state: WorkflowState,
    parser_service: ParserService,
    llm_service: Optional[LLMService] = None,
    use_llm: bool = False,
) -> dict:
    """
    Parse raw text into structured data.

    Uses text parser by default. LLM parsing can be enabled via use_llm flag.

    Args:
        state: Current workflow state
        parser_service: Text parser service instance
        llm_service: LLM service instance (optional, for LLM-based parsing)
        use_llm: Whether to use LLM for parsing (default: False)

    Returns:
        Dict with consultation_data or meeting_data (and optionally parse_error)
    """
    content = state.get("content", "")

    # LLM-based parsing (disabled by default, kept for future use)
    if use_llm and llm_service is not None:
        return await _parse_with_llm(content, llm_service)

    # Text parser-based parsing (default)
    return _parse_with_parser(content, parser_service)


def _parse_with_parser(content: str, parser_service: ParserService) -> dict:
    """Parse content using text parser."""
    try:
        consultation_data = parser_service.parse_consultation_text(content)
        logger.info(f"Successfully parsed consultation for: {consultation_data.basic_info.name}")
        return {"consultation_data": consultation_data, "parse_error": None}

    except Exception as e:
        logger.warning(f"Parsing failed: {e}")
        # Create minimal fallback data
        from mnf.models.consultation import (
            BasicInfo,
            Step1Immigration,
            Step2Timing,
            Step3Children,
            Step4Residence,
            Step5PriorConsultation,
            Step6VisaStatus,
            Step7Contact,
            Step8Additional,
        )

        fallback_data = ConsultationData(
            basic_info=BasicInfo(
                name="[Parsing Failed]",
                consultation_status="파싱 실패",
                consultation_datetime="",
                submission_datetime="",
            ),
            step1_immigration=Step1Immigration(reasons=[], other_reason=None),
            step2_timing=Step2Timing(preferred_timing=""),
            step3_children=Step3Children(has_children=False, child_count=None, birth_years=[]),
            step4_residence=Step4Residence(location=""),
            step5_prior_consultation=Step5PriorConsultation(
                has_experience=False, categories=[], other_info=None
            ),
            step6_visa_status=Step6VisaStatus(status=""),
            step7_contact=Step7Contact(name="", preferred_time="", phone="", email=""),
            step8_additional=Step8Additional(content=""),
            raw_content=content,
        )

        return {"consultation_data": fallback_data, "parse_error": str(e)}


async def _parse_with_llm(content: str, llm_service: LLMService) -> dict:
    """Parse content using LLM (legacy, kept for future use)."""
    try:
        meeting_data = await llm_service.parse_meeting_text(content)
        logger.info(f"Successfully parsed meeting with LLM: {meeting_data.title}")
        return {"meeting_data": meeting_data, "parse_error": None}

    except Exception as e:
        logger.warning(f"LLM parsing failed, using fallback: {e}")

        fallback_data = MeetingData(
            title="[Parsing Failed] 회의록",
            participants=[],
            summary=["원본 텍스트를 파싱하지 못했습니다. 아래 원본 텍스트를 확인해주세요."],
            action_items=[],
            tags=["Parsing Failed"],
        )

        return {"meeting_data": fallback_data, "parse_error": str(e)}
