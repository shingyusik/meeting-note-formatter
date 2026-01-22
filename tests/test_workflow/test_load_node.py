"""Tests for load node."""

from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest

from mnf.models.consultation import ConsultationData
from mnf.models.meeting import MeetingData
from mnf.workflow.nodes.load import load_node


class TestLoadNodeConsultation:
    """Tests for load_node with consultation data."""

    @pytest.mark.asyncio
    async def test_load_node_consultation_success(
        self,
        sample_consultation_data: ConsultationData,
    ):
        """Test successful consultation page creation."""
        state = {
            "consultation_data": sample_consultation_data,
            "content": "Original content",
        }

        mock_notion = MagicMock()
        mock_notion.create_consultation_page = AsyncMock(return_value="https://notion.so/page-123")

        result = await load_node(state, mock_notion)  # type: ignore

        assert result["page_url"] == "https://notion.so/page-123"
        assert result["error"] is None

    @pytest.mark.asyncio
    async def test_load_node_consultation_no_data(self):
        """Test loading when no consultation data."""
        state = {
            "consultation_data": None,
            "content": "Content",
        }

        mock_notion = MagicMock()

        result = await load_node(state, mock_notion)  # type: ignore

        assert "error" in result
        assert "No data to load" in result["error"]

    @pytest.mark.asyncio
    async def test_load_node_consultation_api_error(
        self,
        sample_consultation_data: ConsultationData,
    ):
        """Test handling of Notion API errors for consultation."""
        state = {
            "consultation_data": sample_consultation_data,
            "content": "Content",
        }

        mock_notion = MagicMock()
        mock_notion.create_consultation_page = AsyncMock(side_effect=Exception("Notion API error"))

        result = await load_node(state, mock_notion)  # type: ignore

        assert "error" in result
        assert "Notion API error" in result["error"]


class TestLoadNodeMeeting:
    """Tests for load_node with meeting data (legacy, for LLM)."""

    @pytest.mark.asyncio
    async def test_load_node_meeting_success(
        self,
        sample_meeting_data: MeetingData,
        sample_timestamp: datetime,
    ):
        """Test successful meeting page creation."""
        state = {
            "meeting_data": sample_meeting_data,
            "source": "Zoom",
            "content": "Original content",
            "timestamp": sample_timestamp,
        }

        mock_notion = MagicMock()
        mock_notion.create_meeting_page = AsyncMock(return_value="https://notion.so/page-123")

        result = await load_node(state, mock_notion)  # type: ignore

        assert result["page_url"] == "https://notion.so/page-123"
        assert result["error"] is None

    @pytest.mark.asyncio
    async def test_load_node_meeting_no_data(
        self,
        sample_timestamp: datetime,
    ):
        """Test loading when no meeting data."""
        state = {
            "meeting_data": None,
            "source": "Zoom",
            "content": "Content",
            "timestamp": sample_timestamp,
        }

        mock_notion = MagicMock()

        result = await load_node(state, mock_notion)  # type: ignore

        assert "error" in result
        assert "No data to load" in result["error"]
        mock_notion.create_meeting_page.assert_not_called()

    @pytest.mark.asyncio
    async def test_load_node_meeting_api_error(
        self,
        sample_meeting_data: MeetingData,
        sample_timestamp: datetime,
    ):
        """Test handling of Notion API errors for meeting."""
        state = {
            "meeting_data": sample_meeting_data,
            "source": "Zoom",
            "content": "Content",
            "timestamp": sample_timestamp,
        }

        mock_notion = MagicMock()
        mock_notion.create_meeting_page = AsyncMock(side_effect=Exception("Notion API error"))

        result = await load_node(state, mock_notion)  # type: ignore

        assert "error" in result
        assert "Notion API error" in result["error"]


class TestLoadNodePriority:
    """Tests for load_node data priority."""

    @pytest.mark.asyncio
    async def test_consultation_data_preferred_over_meeting(
        self,
        sample_consultation_data: ConsultationData,
        sample_meeting_data: MeetingData,
        sample_timestamp: datetime,
    ):
        """Test that consultation data is preferred when both exist."""
        state = {
            "consultation_data": sample_consultation_data,
            "meeting_data": sample_meeting_data,
            "source": "Zoom",
            "content": "Content",
            "timestamp": sample_timestamp,
        }

        mock_notion = MagicMock()
        mock_notion.create_consultation_page = AsyncMock(
            return_value="https://notion.so/consultation-page"
        )
        mock_notion.create_meeting_page = AsyncMock(return_value="https://notion.so/meeting-page")

        result = await load_node(state, mock_notion)  # type: ignore

        # Should use consultation page, not meeting page
        assert result["page_url"] == "https://notion.so/consultation-page"
        mock_notion.create_consultation_page.assert_called_once()
        mock_notion.create_meeting_page.assert_not_called()
