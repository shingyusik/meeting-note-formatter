"""Load node - Create Notion page with parsed data."""

import logging

from mnf.services.notion import NotionService
from mnf.workflow.state import WorkflowState

logger = logging.getLogger(__name__)


async def load_node(state: WorkflowState, notion_service: NotionService) -> dict:
    """
    Load parsed data into Notion as a new page.

    Supports both consultation data (text parser) and meeting data (LLM).

    Args:
        state: Current workflow state
        notion_service: Notion service instance

    Returns:
        Dict with page_url on success, or error on failure
    """
    consultation_data = state.get("consultation_data")
    meeting_data = state.get("meeting_data")

    # Prefer consultation data (text parser) over meeting data (LLM)
    if consultation_data is not None:
        return await _load_consultation(consultation_data, notion_service)
    elif meeting_data is not None:
        return await _load_meeting(state, meeting_data, notion_service)
    else:
        return {"error": "No data to load"}


async def _load_consultation(consultation_data, notion_service: NotionService) -> dict:
    """Load consultation data to Notion."""
    try:
        page_url = await notion_service.create_consultation_page(data=consultation_data)
        logger.info(f"Created Notion consultation page: {page_url}")
        return {"page_url": page_url, "error": None}

    except Exception as e:
        logger.error(f"Failed to create Notion page: {e}")
        return {"error": f"Notion API error: {e}"}


async def _load_meeting(state: WorkflowState, meeting_data, notion_service: NotionService) -> dict:
    """Load meeting data to Notion (legacy, for LLM-based parsing)."""
    try:
        page_url = await notion_service.create_meeting_page(
            data=meeting_data,
            source=state.get("source", "Manual"),
            timestamp=state["timestamp"],
            original_content=state.get("content", ""),
        )
        logger.info(f"Created Notion meeting page: {page_url}")
        return {"page_url": page_url, "error": None}

    except Exception as e:
        logger.error(f"Failed to create Notion page: {e}")
        return {"error": f"Notion API error: {e}"}
