"""Tests for map node."""


from mnf.models.meeting import MeetingData
from mnf.workflow.nodes.map import map_node


class TestMapNode:
    """Tests for map_node."""

    def test_map_node_success(self, sample_meeting_data: MeetingData):
        """Test successful mapping validation."""
        state = {"meeting_data": sample_meeting_data}

        result = map_node(state)

        # Should return empty dict (pass-through)
        assert result == {}

    def test_map_node_no_data(self):
        """Test mapping when no meeting data available."""
        state = {"meeting_data": None}

        result = map_node(state)

        assert "error" in result
        assert "No meeting data" in result["error"]

    def test_map_node_missing_key(self):
        """Test mapping when meeting_data key is missing."""
        state = {}

        result = map_node(state)

        assert "error" in result
