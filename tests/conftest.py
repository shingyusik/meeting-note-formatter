"""Pytest fixtures for tests."""

from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient

from mnf.config import Settings, get_settings
from mnf.main import app
from mnf.models.meeting import MeetingData


@pytest.fixture
def mock_settings() -> Settings:
    """Mock settings for testing."""
    return Settings(
        openai_api_key="test-openai-key",
        openai_model="gpt-4o-mini",
        notion_api_key="test-notion-key",
        notion_database_id="test-database-id",
        auth_token="test-auth-token",
    )


@pytest.fixture
def sample_meeting_data() -> MeetingData:
    """Sample meeting data for testing."""
    return MeetingData(
        title="Weekly Team Standup",
        participants=["Alice", "Bob", "Charlie"],
        summary=[
            "Discussed Q1 roadmap progress",
            "Reviewed sprint backlog",
            "Identified blockers for deployment",
        ],
        action_items=[
            "Alice to complete API documentation",
            "Bob to fix authentication bug",
            "Charlie to schedule user testing",
        ],
        tags=["Development", "Planning"],
    )


@pytest.fixture
def sample_meeting_content() -> str:
    """Sample meeting note content for testing."""
    return """
    Weekly Team Standup - January 22, 2026

    Attendees: Alice, Bob, Charlie

    Discussion:
    - Reviewed Q1 roadmap progress - on track for delivery
    - Sprint backlog review - 15 items remaining
    - Deployment blockers - waiting for security review

    Action Items:
    - Alice: Complete API documentation by Friday
    - Bob: Fix authentication bug - high priority
    - Charlie: Schedule user testing for next week

    Next meeting: Monday 9am
    """


@pytest.fixture
def mock_llm_service(sample_meeting_data: MeetingData):
    """Mock LLM service."""
    mock = MagicMock()
    mock.parse_meeting_text = AsyncMock(return_value=sample_meeting_data)
    return mock


@pytest.fixture
def mock_notion_service():
    """Mock Notion service."""
    mock = MagicMock()
    mock.create_meeting_page = AsyncMock(return_value="https://notion.so/test-page-id")
    return mock


@pytest.fixture
def test_client(mock_settings: Settings) -> TestClient:
    """Test client with mocked settings using FastAPI dependency override."""
    # Override the get_settings dependency
    app.dependency_overrides[get_settings] = lambda: mock_settings

    client = TestClient(app)
    yield client

    # Clean up
    app.dependency_overrides.clear()


@pytest.fixture
def sample_timestamp() -> datetime:
    """Sample timestamp for testing."""
    return datetime(2026, 1, 22, 10, 0, 0, tzinfo=timezone.utc)
