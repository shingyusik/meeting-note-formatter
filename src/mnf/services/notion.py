"""Notion Service for creating meeting pages with rich block structure."""

import logging
from datetime import datetime
from typing import Any, Literal

from notion_client import Client

from mnf.config import Settings
from mnf.models.meeting import MeetingData
from mnf.utils.chunking import chunk_text

logger = logging.getLogger(__name__)


class NotionService:
    """Service for creating Notion pages with meeting notes."""

    def __init__(self, settings: Settings) -> None:
        """Initialize Notion service with settings."""
        self.client = Client(auth=settings.notion_api_key)
        self.database_id = settings.notion_database_id

    async def create_meeting_page(
        self,
        data: MeetingData,
        source: Literal["Zoom", "Phone", "Manual"],
        timestamp: datetime,
        original_content: str,
    ) -> str:
        """
        Create a Notion page with structured meeting notes.

        Args:
            data: Structured meeting data
            source: Source of the meeting notes
            timestamp: Meeting timestamp
            original_content: Original raw text for toggle block

        Returns:
            URL of the created Notion page
        """
        # Create page with properties
        page = self.client.pages.create(
            parent={"database_id": self.database_id},
            properties=self._build_properties(data, source, timestamp),
        )

        page_id = page["id"]
        logger.info(f"Created Notion page: {page_id}")

        # Append content blocks
        blocks = self._build_blocks(data, original_content)
        if blocks:
            self.client.blocks.children.append(block_id=page_id, children=blocks)
            logger.info(f"Appended {len(blocks)} blocks to page")

        return page["url"]

    def _build_properties(
        self,
        data: MeetingData,
        source: Literal["Zoom", "Phone", "Manual"],
        timestamp: datetime,
    ) -> dict[str, Any]:
        """Build Notion page properties."""
        return {
            "Name": {"title": [{"text": {"content": data.title}}]},
            "Date": {"date": {"start": timestamp.isoformat()}},
            "Source": {"select": {"name": source}},
            "Tags": {"multi_select": [{"name": tag} for tag in data.tags]},
        }

    def _build_blocks(self, data: MeetingData, original_content: str) -> list[dict[str, Any]]:
        """Build Notion content blocks."""
        blocks: list[dict[str, Any]] = []

        # 1. Callout block with summary (💡 핵심 요약)
        if data.summary:
            # Build bulleted list items for summary inside callout
            summary_text = "\n".join(f"• {point}" for point in data.summary)
            blocks.append(self._callout_block(summary_text, emoji="💡", color="gray_background"))

        # 2. Heading + To-do blocks (✅ Action Items)
        if data.action_items:
            blocks.append(self._heading_2_block("✅ Action Items"))
            for item in data.action_items:
                blocks.append(self._todo_block(item))

        # 3. Toggle block with original text (📜 원본 텍스트)
        if original_content:
            toggle_children = self._build_paragraph_blocks(original_content)
            blocks.append(self._toggle_block("📜 원본 텍스트", toggle_children))

        return blocks

    def _build_paragraph_blocks(self, text: str) -> list[dict[str, Any]]:
        """Build paragraph blocks, chunking if necessary for 2000 char limit."""
        chunks = chunk_text(text, max_length=2000)
        return [self._paragraph_block(chunk) for chunk in chunks]

    def _callout_block(
        self, text: str, emoji: str = "💡", color: str = "gray_background"
    ) -> dict[str, Any]:
        """Create a callout block."""
        return {
            "object": "block",
            "type": "callout",
            "callout": {
                "rich_text": [{"type": "text", "text": {"content": text}}],
                "icon": {"type": "emoji", "emoji": emoji},
                "color": color,
            },
        }

    def _heading_2_block(self, text: str) -> dict[str, Any]:
        """Create a heading 2 block."""
        return {
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": text}}],
                "color": "default",
            },
        }

    def _todo_block(self, text: str, checked: bool = False) -> dict[str, Any]:
        """Create a to-do block."""
        return {
            "object": "block",
            "type": "to_do",
            "to_do": {
                "rich_text": [{"type": "text", "text": {"content": text}}],
                "checked": checked,
                "color": "default",
            },
        }

    def _toggle_block(self, title: str, children: list[dict[str, Any]]) -> dict[str, Any]:
        """Create a toggle block with children."""
        return {
            "object": "block",
            "type": "toggle",
            "toggle": {
                "rich_text": [{"type": "text", "text": {"content": title}}],
                "color": "default",
                "children": children,
            },
        }

    def _paragraph_block(self, text: str) -> dict[str, Any]:
        """Create a paragraph block."""
        return {
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [{"type": "text", "text": {"content": text}}],
                "color": "default",
            },
        }
