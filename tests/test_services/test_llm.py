"""Tests for LLM service."""

from unittest.mock import MagicMock, patch

import pytest

from mnf.models.meeting import MeetingData
from mnf.services.llm import LLMService


@pytest.fixture
def llm_service(mock_settings):
    """Create LLM service with mocked OpenAI client."""
    with patch("mnf.services.llm.OpenAI") as mock_openai:
        service = LLMService(mock_settings)
        service.client = mock_openai.return_value
        yield service


class TestLLMService:
    """Tests for LLMService."""

    @pytest.mark.asyncio
    async def test_parse_meeting_text_success(
        self, llm_service: LLMService, sample_meeting_content: str
    ):
        """Test successful parsing of meeting text."""
        # Mock the OpenAI response
        mock_parsed = MeetingData(
            title="Weekly Team Standup",
            participants=["Alice", "Bob", "Charlie"],
            summary=["Reviewed Q1 roadmap progress"],
            action_items=["Alice to complete API documentation"],
            tags=["Development"],
        )

        mock_message = MagicMock()
        mock_message.parsed = mock_parsed
        mock_message.refusal = None

        mock_choice = MagicMock()
        mock_choice.message = mock_message

        mock_completion = MagicMock()
        mock_completion.choices = [mock_choice]

        llm_service.client.beta.chat.completions.parse.return_value = mock_completion

        # Call the service
        result = await llm_service.parse_meeting_text(sample_meeting_content)

        # Verify
        assert result.title == "Weekly Team Standup"
        assert len(result.participants) == 3
        assert len(result.summary) == 1
        assert len(result.action_items) == 1

    @pytest.mark.asyncio
    async def test_parse_meeting_text_refusal(
        self, llm_service: LLMService, sample_meeting_content: str
    ):
        """Test handling of LLM refusal."""
        mock_message = MagicMock()
        mock_message.parsed = None
        mock_message.refusal = "Content policy violation"

        mock_choice = MagicMock()
        mock_choice.message = mock_message

        mock_completion = MagicMock()
        mock_completion.choices = [mock_choice]

        llm_service.client.beta.chat.completions.parse.return_value = mock_completion

        # Should raise ValueError
        with pytest.raises(ValueError, match="LLM refused"):
            await llm_service.parse_meeting_text(sample_meeting_content)

    @pytest.mark.asyncio
    async def test_parse_meeting_text_api_error(
        self, llm_service: LLMService, sample_meeting_content: str
    ):
        """Test handling of API errors."""
        llm_service.client.beta.chat.completions.parse.side_effect = Exception("API Error")

        with pytest.raises(Exception, match="API Error"):
            await llm_service.parse_meeting_text(sample_meeting_content)
