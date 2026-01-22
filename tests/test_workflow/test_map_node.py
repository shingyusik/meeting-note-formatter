"""Tests for map node."""

from mnf.models.consultation import ConsultationData
from mnf.models.meeting import MeetingData
from mnf.workflow.nodes.map import map_node


class TestMapNodeConsultation:
    """Tests for map_node with consultation data."""

    def test_map_node_consultation_success(
        self,
        sample_consultation_data: ConsultationData,
    ):
        """Test successful mapping validation with consultation data."""
        state = {"consultation_data": sample_consultation_data}

        result = map_node(state)  # type: ignore

        # Should return empty dict (pass-through)
        assert result == {}

    def test_map_node_no_consultation_data(self):
        """Test mapping when no consultation data available."""
        state = {"consultation_data": None}

        result = map_node(state)  # type: ignore

        assert "error" in result
        assert "No data available" in result["error"]


class TestMapNodeMeeting:
    """Tests for map_node with meeting data (legacy, for LLM)."""

    def test_map_node_meeting_success(
        self,
        sample_meeting_data: MeetingData,
    ):
        """Test successful mapping validation with meeting data."""
        state = {"meeting_data": sample_meeting_data}

        result = map_node(state)  # type: ignore

        # Should return empty dict (pass-through)
        assert result == {}

    def test_map_node_no_meeting_data(self):
        """Test mapping when no meeting data available."""
        state = {"meeting_data": None}

        result = map_node(state)  # type: ignore

        assert "error" in result
        assert "No data available" in result["error"]


class TestMapNodeMissingKey:
    """Tests for map_node with missing keys."""

    def test_map_node_empty_state(self):
        """Test mapping when state is empty."""
        state = {}

        result = map_node(state)  # type: ignore

        assert "error" in result
