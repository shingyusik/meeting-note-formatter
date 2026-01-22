"""Tests for Notion service."""

from datetime import datetime
from unittest.mock import patch

import pytest

from mnf.models.consultation import ConsultationData
from mnf.models.meeting import MeetingData
from mnf.services.notion import NotionService


@pytest.fixture
def notion_service(mock_settings):
    """Create Notion service with mocked client."""
    with patch("mnf.services.notion.Client") as mock_client:
        service = NotionService(mock_settings)
        service.client = mock_client.return_value
        yield service


class TestNotionServiceConsultation:
    """Tests for NotionService consultation page creation."""

    @pytest.mark.asyncio
    async def test_create_consultation_page_success(
        self,
        notion_service: NotionService,
        sample_consultation_data: ConsultationData,
    ):
        """Test successful consultation page creation."""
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
        result = await notion_service.create_consultation_page(
            data=sample_consultation_data,
        )

        # Verify
        assert result == "https://notion.so/test-page-id"
        notion_service.client.pages.create.assert_called_once()
        notion_service.client.blocks.children.append.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_consultation_page_properties(
        self,
        notion_service: NotionService,
        sample_consultation_data: ConsultationData,
    ):
        """Test that consultation page properties are correctly formatted."""
        notion_service.client.pages.create.return_value = {
            "id": "test-page-id",
            "url": "https://notion.so/test-page-id",
        }
        notion_service.client.blocks.children.append.return_value = {"results": []}

        await notion_service.create_consultation_page(
            data=sample_consultation_data,
        )

        # Get the call arguments
        call_args = notion_service.client.pages.create.call_args
        properties = call_args.kwargs["properties"]

        # Verify properties structure
        assert "Name" in properties
        assert properties["Name"]["title"][0]["text"]["content"] == "Kim Jimyeong"

        assert "Date" in properties
        assert "date" in properties["Date"]

        assert "Status" in properties
        assert properties["Status"]["select"]["name"] == "상담 대기"

    def test_build_consultation_blocks_structure(
        self,
        notion_service: NotionService,
        sample_consultation_data: ConsultationData,
    ):
        """Test that consultation blocks are correctly structured."""
        blocks = notion_service._build_consultation_blocks(sample_consultation_data)

        # Should have multiple sections
        assert len(blocks) > 10

        # Should have heading blocks
        heading_blocks = [b for b in blocks if b["type"] == "heading_2"]
        assert len(heading_blocks) >= 8  # 기본 정보 + STEP 1-8

        # Should have bulleted list blocks
        list_blocks = [b for b in blocks if b["type"] == "bulleted_list_item"]
        assert len(list_blocks) > 0

        # Should have divider blocks
        divider_blocks = [b for b in blocks if b["type"] == "divider"]
        assert len(divider_blocks) >= 7

    def test_build_consultation_blocks_with_raw_content(
        self,
        notion_service: NotionService,
        sample_consultation_data: ConsultationData,
    ):
        """Test that toggle block is included when raw content exists."""
        # Ensure raw_content is set
        sample_consultation_data.raw_content = "Test raw content"

        blocks = notion_service._build_consultation_blocks(sample_consultation_data)

        # Should have a toggle block at the end
        toggle_blocks = [b for b in blocks if b["type"] == "toggle"]
        assert len(toggle_blocks) == 1
        assert "원본 텍스트" in toggle_blocks[0]["toggle"]["rich_text"][0]["text"]["content"]


class TestNotionServiceMeeting:
    """Tests for NotionService meeting page creation (legacy, for LLM)."""

    @pytest.mark.asyncio
    async def test_create_meeting_page_success(
        self,
        notion_service: NotionService,
        sample_meeting_data: MeetingData,
        sample_timestamp: datetime,
    ):
        """Test successful meeting page creation."""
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
        """Test that meeting page properties are correctly formatted."""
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

    def test_build_meeting_blocks_structure(
        self,
        notion_service: NotionService,
        sample_meeting_data: MeetingData,
    ):
        """Test that meeting blocks are correctly structured."""
        blocks = notion_service._build_meeting_blocks(sample_meeting_data, "Original text")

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

    def test_build_meeting_blocks_empty_action_items(
        self,
        notion_service: NotionService,
    ):
        """Test meeting blocks when no action items."""
        data = MeetingData(
            title="Test Meeting",
            participants=[],
            summary=["Summary point"],
            action_items=[],
            tags=[],
        )

        blocks = notion_service._build_meeting_blocks(data, "Original text")

        # Should not have heading or todo blocks
        todo_blocks = [b for b in blocks if b["type"] == "to_do"]
        assert len(todo_blocks) == 0

        heading_blocks = [b for b in blocks if b["type"] == "heading_2"]
        assert len(heading_blocks) == 0
