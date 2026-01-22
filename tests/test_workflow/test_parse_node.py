"""Tests for parse node."""

from unittest.mock import MagicMock

import pytest

from mnf.models.consultation import ConsultationData
from mnf.models.meeting import MeetingData
from mnf.workflow.nodes.parse import parse_node


class TestParseNodeWithParser:
    """Tests for parse_node using text parser (default mode)."""

    @pytest.mark.asyncio
    async def test_parse_node_success(
        self,
        sample_consultation_data: ConsultationData,
    ):
        """Test successful parsing with text parser."""
        state = {"content": "Consultation content..."}

        mock_parser = MagicMock()
        mock_parser.parse_consultation_text = MagicMock(return_value=sample_consultation_data)

        result = await parse_node(state, mock_parser, use_llm=False)

        assert result["consultation_data"] == sample_consultation_data
        assert result["parse_error"] is None

    @pytest.mark.asyncio
    async def test_parse_node_failure_fallback(self):
        """Test fallback when text parser fails."""
        state = {"content": "Invalid content..."}

        mock_parser = MagicMock()
        mock_parser.parse_consultation_text = MagicMock(side_effect=Exception("Parse error"))

        result = await parse_node(state, mock_parser, use_llm=False)

        # Should return fallback data
        assert result["consultation_data"] is not None
        assert "[Parsing Failed]" in result["consultation_data"].basic_info.name
        assert result["parse_error"] == "Parse error"

    @pytest.mark.asyncio
    async def test_parse_node_fallback_structure(self):
        """Test that fallback data has correct structure."""
        state = {"content": "Invalid content..."}

        mock_parser = MagicMock()
        mock_parser.parse_consultation_text = MagicMock(side_effect=Exception("Error"))

        result = await parse_node(state, mock_parser, use_llm=False)

        fallback = result["consultation_data"]
        assert fallback.basic_info.name == "[Parsing Failed]"
        assert fallback.basic_info.consultation_status == "파싱 실패"


class TestParseNodeWithLLM:
    """Tests for parse_node using LLM (legacy mode)."""

    @pytest.mark.asyncio
    async def test_parse_node_llm_success(
        self,
        sample_meeting_data: MeetingData,
        mock_llm_service,
    ):
        """Test successful parsing with LLM."""
        state = {"content": "Meeting notes..."}

        mock_parser = MagicMock()  # Parser not used when use_llm=True

        result = await parse_node(
            state,
            mock_parser,
            llm_service=mock_llm_service,
            use_llm=True,
        )

        assert result["meeting_data"] == sample_meeting_data
        assert result["parse_error"] is None

    @pytest.mark.asyncio
    async def test_parse_node_llm_failure_fallback(
        self,
        mock_llm_service,
    ):
        """Test fallback when LLM parsing fails."""
        state = {"content": "Meeting notes..."}

        mock_parser = MagicMock()
        mock_llm_service.parse_meeting_text.side_effect = Exception("LLM error")

        result = await parse_node(
            state,
            mock_parser,
            llm_service=mock_llm_service,
            use_llm=True,
        )

        # Should return fallback meeting data
        assert result["meeting_data"] is not None
        assert "[Parsing Failed]" in result["meeting_data"].title
        assert result["parse_error"] == "LLM error"

    @pytest.mark.asyncio
    async def test_parse_node_llm_fallback_structure(
        self,
        mock_llm_service,
    ):
        """Test that LLM fallback data has correct structure."""
        state = {"content": "Meeting notes..."}

        mock_parser = MagicMock()
        mock_llm_service.parse_meeting_text.side_effect = Exception("Error")

        result = await parse_node(
            state,
            mock_parser,
            llm_service=mock_llm_service,
            use_llm=True,
        )

        fallback = result["meeting_data"]
        assert fallback.title == "[Parsing Failed] 회의록"
        assert len(fallback.summary) == 1
        assert "Parsing Failed" in fallback.tags
