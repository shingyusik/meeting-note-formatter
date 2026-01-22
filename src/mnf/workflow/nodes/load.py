"""Load node - Create Notion page with meeting data."""

import logging

from mnf.services.notion import NotionService
from mnf.workflow.state import WorkflowState

logger = logging.getLogger(__name__)


async def load_node(state: WorkflowState, notion_service: NotionService) -> dict:
    """
    Load meeting data into Notion as a new page.

    Args:
        state: Current workflow state
        notion_service: Notion service instance

    Returns:
        Dict with page_url on success, or error on failure
    """
    meeting_data = state.get("meeting_data")

    if meeting_data is None:
        return {"error": "No meeting data to load"}

    try:
        page_url = await notion_service.create_meeting_page(
            data=meeting_data,
            source=state["source"],
            timestamp=state["timestamp"],
            original_content=state["content"],
        )

        logger.info(f"Created Notion page: {page_url}")
        return {"page_url": page_url, "error": None}

    except Exception as e:
        logger.error(f"Failed to create Notion page: {e}")
        return {"error": f"Notion API error: {e}"}
