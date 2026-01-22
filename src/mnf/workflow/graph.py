"""LangGraph workflow definition."""

import logging
from functools import partial

from langgraph.graph import END, StateGraph

from mnf.config import Settings
from mnf.services.llm import LLMService
from mnf.services.notion import NotionService
from mnf.workflow.nodes.load import load_node
from mnf.workflow.nodes.map import map_node
from mnf.workflow.nodes.parse import parse_node
from mnf.workflow.state import WorkflowState

logger = logging.getLogger(__name__)


def should_continue(state: WorkflowState) -> str:
    """Determine next step based on state."""
    if state.get("error"):
        return "end"
    return "continue"


def create_workflow(settings: Settings) -> StateGraph:
    """
    Create and compile the LangGraph workflow.

    Workflow: START -> parse -> map -> load -> END

    Args:
        settings: Application settings

    Returns:
        Compiled LangGraph workflow
    """
    # Initialize services
    llm_service = LLMService(settings)
    notion_service = NotionService(settings)

    # Create graph
    workflow = StateGraph(WorkflowState)

    # Add nodes with injected services
    workflow.add_node("parse", partial(parse_node, llm_service=llm_service))
    workflow.add_node("map", map_node)
    workflow.add_node("load", partial(load_node, notion_service=notion_service))

    # Define edges
    workflow.set_entry_point("parse")
    workflow.add_edge("parse", "map")
    workflow.add_conditional_edges(
        "map",
        should_continue,
        {
            "continue": "load",
            "end": END,
        },
    )
    workflow.add_edge("load", END)

    # Compile and return
    compiled = workflow.compile()
    logger.info("Workflow compiled successfully")

    return compiled
