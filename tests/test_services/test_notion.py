"""Tests for Notion service."""

from datetime import datetime
from unittest.mock import patch

import pytest

from mnf.models.meeting import MeetingData
from mnf.services.notion import NotionService


@pytest.fixture
def notion_service(mock_settings):
    """Create Notion service with mocked client."""
    with patch("mnf.services.notion.Client") as mock_client:
        service = NotionService(mock_settings)
        service.client = mock_client.return_value
        yield service


class TestNotionService:
    """Tests for NotionService."""

    @pytest.mark.asyncio
    async def test_create_meeting_page_success(
        self,
        notion_service: NotionService,
        sample_meeting_data: MeetingData,
        sample_timestamp: datetime,
    ):
        """Test successful page creation."""
        # Mock page creation response
        notion_service.client.pages.create.return_value = {
            "id": "test-page-id",
            "url": "https://notion.so/test-page-id",
        }

        # Mock blocks append
        notion_service.client.blocks.children.append.return_value = {
            "results": [{"id": "block-1"}, {"id": "block-2"}]
        }

        # Call service
        result = await notion_service.create_meeting_page(
            data=sample_meeting_data,
            source="Zoom",
            timestamp=sample_timestamp,
            original_content="Original meeting text...",
        )

        # Verify
        assert result == "https://notion.so/test-page-id"
        notion_service.client.pages.create.assert_called_once()
        notion_service.client.blocks.children.append.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_meeting_page_properties(
        self,
        notion_service: NotionService,
        sample_meeting_data: MeetingData,
        sample_timestamp: datetime,
    ):
        """Test that page properties are correctly formatted."""
        notion_service.client.pages.create.return_value = {
            "id": "test-page-id",
            "url": "https://notion.so/test-page-id",
        }
        notion_service.client.blocks.children.append.return_value = {"results": []}

        await notion_service.create_meeting_page(
            data=sample_meeting_data,
            source="Zoom",
            timestamp=sample_timestamp,
            original_content="test",
        )

        # Get the call arguments
        call_args = notion_service.client.pages.create.call_args
        properties = call_args.kwargs["properties"]

        # Verify properties structure
        assert "Name" in properties
        assert properties["Name"]["title"][0]["text"]["content"] == "Weekly Team Standup"

        assert "Date" in properties
        assert "date" in properties["Date"]

        assert "Source" in properties
        assert properties["Source"]["select"]["name"] == "Zoom"

        assert "Tags" in properties
        assert len(properties["Tags"]["multi_select"]) == 2

    def test_build_blocks_structure(
        self,
        notion_service: NotionService,
        sample_meeting_data: MeetingData,
    ):
        """Test that blocks are correctly structured."""
        blocks = notion_service._build_blocks(sample_meeting_data, "Original text")

        # Should have: callout, heading, 3 todos, toggle
        assert len(blocks) >= 5

        # First block should be callout
        assert blocks[0]["type"] == "callout"
        assert blocks[0]["callout"]["icon"]["emoji"] == "💡"

        # Second block should be heading
        assert blocks[1]["type"] == "heading_2"
        assert "Action Items" in blocks[1]["heading_2"]["rich_text"][0]["text"]["content"]

        # Next blocks should be to_do
        todo_blocks = [b for b in blocks if b["type"] == "to_do"]
        assert len(todo_blocks) == 3

        # Last block should be toggle
        assert blocks[-1]["type"] == "toggle"
        assert "원본 텍스트" in blocks[-1]["toggle"]["rich_text"][0]["text"]["content"]

    def test_build_blocks_empty_action_items(
        self,
        notion_service: NotionService,
    ):
        """Test blocks when no action items."""
        data = MeetingData(
            title="Test Meeting",
            participants=[],
            summary=["Summary point"],
            action_items=[],
            tags=[],
        )

        blocks = notion_service._build_blocks(data, "Original text")

        # Should not have heading or todo blocks
        todo_blocks = [b for b in blocks if b["type"] == "to_do"]
        assert len(todo_blocks) == 0

        heading_blocks = [b for b in blocks if b["type"] == "heading_2"]
        assert len(heading_blocks) == 0
