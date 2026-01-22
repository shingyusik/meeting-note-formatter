"""LangGraph workflow definition."""

import logging
from functools import partial
from typing import Optional

from langgraph.graph import END, StateGraph

from mnf.config import Settings
from mnf.services.llm import LLMService
from mnf.services.notion import NotionService
from mnf.services.parser import ParserService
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

    By default, uses text parser. LLM parsing can be enabled via settings.use_llm_parser.

    Args:
        settings: Application settings

    Returns:
        Compiled LangGraph workflow
    """
    # Initialize services
    parser_service = ParserService()
    notion_service = NotionService(settings)

    # LLM service (optional - only initialized if enabled and API key is present)
    llm_service: Optional[LLMService] = None
    if settings.use_llm_parser and settings.openai_api_key:
        llm_service = LLMService(settings)
        logger.info("LLM parsing enabled")
    else:
        logger.info("Using text parser (LLM disabled)")

    # Create graph
    workflow = StateGraph(WorkflowState)

    # Add nodes with injected services
    workflow.add_node(
        "parse",
        partial(
            parse_node,
            parser_service=parser_service,
            llm_service=llm_service,
            use_llm=settings.use_llm_parser,
        ),
    )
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
