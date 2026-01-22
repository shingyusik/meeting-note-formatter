"""Map node - Validation step before loading to Notion."""

import logging

from mnf.workflow.state import WorkflowState

logger = logging.getLogger(__name__)


def map_node(state: WorkflowState) -> dict:
    """
    Map node - validation step before loading.

    The actual block mapping is done in NotionService for encapsulation.
    This node validates that we have the required data to proceed.

    Supports both consultation data (text parser) and meeting data (LLM).

    Args:
        state: Current workflow state

    Returns:
        Empty dict (pass-through) or error state
    """
    consultation_data = state.get("consultation_data")
    meeting_data = state.get("meeting_data")

    # Check if we have any data to process
    if consultation_data is not None:
        logger.info(f"Mapping validated for consultation: {consultation_data.basic_info.name}")
        return {}
    elif meeting_data is not None:
        logger.info(f"Mapping validated for meeting: {meeting_data.title}")
        return {}
    else:
        logger.error("No data available for mapping")
        return {"error": "No data available"}
