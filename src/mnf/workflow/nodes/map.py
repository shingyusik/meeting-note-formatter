"""Map node - Transform MeetingData to Notion blocks (handled in NotionService)."""

import logging

from mnf.workflow.state import WorkflowState

logger = logging.getLogger(__name__)


def map_node(state: WorkflowState) -> dict:
    """
    Map node - validation step before loading.

    The actual block mapping is done in NotionService for encapsulation.
    This node validates that we have the required data to proceed.

    Args:
        state: Current workflow state

    Returns:
        Empty dict (pass-through) or error state
    """
    meeting_data = state.get("meeting_data")

    if meeting_data is None:
        logger.error("No meeting data available for mapping")
        return {"error": "No meeting data available"}

    logger.info(f"Mapping validated for: {meeting_data.title}")
    return {}
