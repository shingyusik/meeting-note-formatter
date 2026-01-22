"""Tests for parse node."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mnf.models.meeting import MeetingData
from mnf.workflow.nodes.parse import parse_node


class TestParseNode:
    """Tests for parse_node."""

    @pytest.mark.asyncio
    async def test_parse_node_success(self, sample_meeting_data: MeetingData):
        """Test successful parsing."""
        state = {"content": "Meeting notes..."}

        mock_llm = MagicMock()
        mock_llm.parse_meeting_text = AsyncMock(return_value=sample_meeting_data)

        result = await parse_node(state, mock_llm)

        assert result["meeting_data"] == sample_meeting_data
        assert result["parse_error"] is None

    @pytest.mark.asyncio
    async def test_parse_node_failure_fallback(self):
        """Test fallback when parsing fails."""
        state = {"content": "Meeting notes..."}

        mock_llm = MagicMock()
        mock_llm.parse_meeting_text = AsyncMock(side_effect=Exception("Parse error"))

        result = await parse_node(state, mock_llm)

        # Should return fallback data
        assert result["meeting_data"] is not None
        assert "[Parsing Failed]" in result["meeting_data"].title
        assert result["parse_error"] == "Parse error"

    @pytest.mark.asyncio
    async def test_parse_node_fallback_structure(self):
        """Test that fallback data has correct structure."""
        state = {"content": "Meeting notes..."}

        mock_llm = MagicMock()
        mock_llm.parse_meeting_text = AsyncMock(side_effect=Exception("Error"))

        result = await parse_node(state, mock_llm)

        fallback = result["meeting_data"]
        assert fallback.title == "[Parsing Failed] 회의록"
        assert len(fallback.summary) == 1
        assert "Parsing Failed" in fallback.tags
