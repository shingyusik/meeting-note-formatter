"""Tests for load node."""

from datetime import datetime
from unittest.mock import AsyncMock, MagicMock

import pytest

from mnf.models.meeting import MeetingData
from mnf.workflow.nodes.load import load_node


class TestLoadNode:
    """Tests for load_node."""

    @pytest.mark.asyncio
    async def test_load_node_success(
        self,
        sample_meeting_data: MeetingData,
        sample_timestamp: datetime,
    ):
        """Test successful page creation."""
        state = {
            "meeting_data": sample_meeting_data,
            "source": "Zoom",
            "content": "Original content",
            "timestamp": sample_timestamp,
        }

        mock_notion = MagicMock()
        mock_notion.create_meeting_page = AsyncMock(return_value="https://notion.so/page-123")

        result = await load_node(state, mock_notion)

        assert result["page_url"] == "https://notion.so/page-123"
        assert result["error"] is None

    @pytest.mark.asyncio
    async def test_load_node_no_data(self, sample_timestamp: datetime):
        """Test loading when no meeting data."""
        state = {
            "meeting_data": None,
            "source": "Zoom",
            "content": "Content",
            "timestamp": sample_timestamp,
        }

        mock_notion = MagicMock()

        result = await load_node(state, mock_notion)

        assert "error" in result
        assert "No meeting data" in result["error"]
        mock_notion.create_meeting_page.assert_not_called()

    @pytest.mark.asyncio
    async def test_load_node_api_error(
        self,
        sample_meeting_data: MeetingData,
        sample_timestamp: datetime,
    ):
        """Test handling of Notion API errors."""
        state = {
            "meeting_data": sample_meeting_data,
            "source": "Zoom",
            "content": "Content",
            "timestamp": sample_timestamp,
        }

        mock_notion = MagicMock()
        mock_notion.create_meeting_page = AsyncMock(side_effect=Exception("Notion API error"))

        result = await load_node(state, mock_notion)

        assert "error" in result
        assert "Notion API error" in result["error"]
