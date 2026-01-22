"""Tests for webhook endpoint."""

from unittest.mock import AsyncMock, MagicMock, patch

from fastapi.testclient import TestClient


class TestWebhookEndpoint:
    """Tests for POST /api/v1/webhook/meeting."""

    def test_health_check(self, test_client: TestClient):
        """Test health check endpoint."""
        response = test_client.get("/health")

        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_webhook_missing_auth_token(self, test_client: TestClient):
        """Test webhook without auth token."""
        response = test_client.post(
            "/api/v1/webhook/meeting",
            json={
                "source": "Zoom",
                "content": "Meeting notes...",
            },
        )

        assert response.status_code == 422  # Missing header

    def test_webhook_invalid_auth_token(self, test_client: TestClient):
        """Test webhook with invalid auth token."""
        response = test_client.post(
            "/api/v1/webhook/meeting",
            headers={"X-Auth-Token": "wrong-token"},
            json={
                "source": "Zoom",
                "content": "Meeting notes...",
            },
        )

        assert response.status_code == 401
        assert "Invalid authentication" in response.json()["detail"]

    def test_webhook_invalid_source(self, test_client: TestClient):
        """Test webhook with invalid source."""
        response = test_client.post(
            "/api/v1/webhook/meeting",
            headers={"X-Auth-Token": "test-auth-token"},
            json={
                "source": "InvalidSource",
                "content": "Meeting notes...",
            },
        )

        assert response.status_code == 422  # Validation error

    def test_webhook_empty_content(self, test_client: TestClient):
        """Test webhook with empty content."""
        response = test_client.post(
            "/api/v1/webhook/meeting",
            headers={"X-Auth-Token": "test-auth-token"},
            json={
                "source": "Zoom",
                "content": "",
            },
        )

        assert response.status_code == 422  # Validation error

    @patch("mnf.api.routes.webhook.create_workflow")
    def test_webhook_success(
        self,
        mock_create_workflow,
        test_client: TestClient,
    ):
        """Test successful webhook processing."""
        # Mock the workflow
        mock_workflow = MagicMock()
        mock_workflow.ainvoke = AsyncMock(
            return_value={
                "page_url": "https://notion.so/test-page",
                "error": None,
            }
        )
        mock_create_workflow.return_value = mock_workflow

        response = test_client.post(
            "/api/v1/webhook/meeting",
            headers={"X-Auth-Token": "test-auth-token"},
            json={
                "source": "Zoom",
                "content": "Weekly team standup meeting notes...",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["page_url"] == "https://notion.so/test-page"

    @patch("mnf.api.routes.webhook.create_workflow")
    def test_webhook_workflow_error(
        self,
        mock_create_workflow,
        test_client: TestClient,
    ):
        """Test webhook when workflow returns error."""
        mock_workflow = MagicMock()
        mock_workflow.ainvoke = AsyncMock(
            return_value={
                "page_url": None,
                "error": "Notion API failed",
            }
        )
        mock_create_workflow.return_value = mock_workflow

        response = test_client.post(
            "/api/v1/webhook/meeting",
            headers={"X-Auth-Token": "test-auth-token"},
            json={
                "source": "Manual",
                "content": "Meeting notes...",
            },
        )

        assert response.status_code == 500
        assert "Notion API failed" in response.json()["detail"]
