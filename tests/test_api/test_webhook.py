"""Tests for webhook endpoint."""

from unittest.mock import AsyncMock, MagicMock, patch

from fastapi.testclient import TestClient


class TestWebhookEndpoint:
    def test_health_check(self, test_client: TestClient):
        response = test_client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_webhook_missing_auth_token(self, test_client: TestClient):
        response = test_client.post(
            "/api/v1/webhook/consultation",
            json={"content": "Consultation data..."},
        )
        assert response.status_code == 422

    def test_webhook_invalid_auth_token(self, test_client: TestClient):
        response = test_client.post(
            "/api/v1/webhook/consultation",
            headers={"X-Auth-Token": "wrong-token"},
            json={"content": "Consultation data..."},
        )
        assert response.status_code == 401
        assert "Invalid authentication" in response.json()["detail"]

    def test_webhook_empty_content(self, test_client: TestClient):
        response = test_client.post(
            "/api/v1/webhook/consultation",
            headers={"X-Auth-Token": "test-auth-token"},
            json={"content": ""},
        )
        assert response.status_code == 422

    @patch("mnf.api.routes.webhook.create_workflow")
    def test_webhook_success(self, mock_create_workflow, test_client: TestClient):
        mock_workflow = MagicMock()
        mock_workflow.ainvoke = AsyncMock(
            return_value={"page_url": "https://notion.so/test-page", "error": None}
        )
        mock_create_workflow.return_value = mock_workflow

        response = test_client.post(
            "/api/v1/webhook/consultation",
            headers={"X-Auth-Token": "test-auth-token"},
            json={"content": "**기본 정보**\n\n**이름:** Test User"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["page_url"] == "https://notion.so/test-page"

    @patch("mnf.api.routes.webhook.create_workflow")
    def test_webhook_workflow_error(self, mock_create_workflow, test_client: TestClient):
        mock_workflow = MagicMock()
        mock_workflow.ainvoke = AsyncMock(
            return_value={"page_url": None, "error": "Notion API failed"}
        )
        mock_create_workflow.return_value = mock_workflow

        response = test_client.post(
            "/api/v1/webhook/consultation",
            headers={"X-Auth-Token": "test-auth-token"},
            json={"content": "Test content"},
        )

        assert response.status_code == 500
        assert "Notion API failed" in response.json()["detail"]
