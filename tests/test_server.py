"""Tests for tutorcruncher-mcp server."""

import json
from unittest.mock import AsyncMock, patch

import pytest

from tutorcruncher_mcp.server import call_tool, list_tools


@pytest.fixture
def mock_client():
    """Create a mock client for testing."""
    return AsyncMock()


@pytest.fixture
def mock_env(monkeypatch):
    """Set up test environment variables (write disabled)."""
    monkeypatch.setenv("TUTORCRUNCHER_API_KEY", "test-api-key")
    monkeypatch.delenv("TUTORCRUNCHER_ALLOW_WRITE", raising=False)


@pytest.fixture
def mock_env_with_write(monkeypatch):
    """Set up test environment variables with write enabled."""
    monkeypatch.setenv("TUTORCRUNCHER_API_KEY", "test-api-key")
    monkeypatch.setenv("TUTORCRUNCHER_ALLOW_WRITE", "true")


class TestListTools:
    """Tests for list_tools function."""

    @pytest.mark.asyncio
    async def test_list_tools_returns_list(self):
        """list_tools should return a list."""
        result = await list_tools()
        assert isinstance(result, list)

    @pytest.mark.asyncio
    async def test_list_tools_has_eight_tools(self):
        """list_tools should return exactly 8 tools."""
        result = await list_tools()
        assert len(result) == 8

    @pytest.mark.asyncio
    async def test_list_tools_has_expected_names(self):
        """list_tools should include all expected tool names."""
        result = await list_tools()
        tool_names = [tool.name for tool in result]
        expected = [
            "list_clients",
            "get_client",
            "list_recipients",
            "list_contractors",
            "list_appointments",
            "create_appointment",
            "list_services",
            "create_client",
        ]
        for name in expected:
            assert name in tool_names


class TestListClients:
    """Tests for list_clients tool."""

    @pytest.mark.asyncio
    async def test_list_clients_returns_clients(self, mock_env, mock_client):
        """list_clients should return list of clients."""
        mock_client.list_clients.return_value = [
            {"id": 1, "first_name": "John", "last_name": "Doe", "email": "john@example.com"}
        ]
        with patch("tutorcruncher_mcp.server.TutorCruncherClient", return_value=mock_client):
            result = await call_tool("list_clients", {"limit": 50})
            assert len(result) == 1
            data = json.loads(result[0].text)
            assert isinstance(data, list)
            assert data[0]["first_name"] == "John"

    @pytest.mark.asyncio
    async def test_list_clients_with_default_limit(self, mock_env, mock_client):
        """list_clients should use default limit of 50."""
        mock_client.list_clients.return_value = []
        with patch("tutorcruncher_mcp.server.TutorCruncherClient", return_value=mock_client):
            await call_tool("list_clients", {})
            mock_client.list_clients.assert_called_once_with(limit=50)


class TestGetClient:
    """Tests for get_client tool."""

    @pytest.mark.asyncio
    async def test_get_client_returns_client(self, mock_env, mock_client):
        """get_client should return a single client."""
        mock_client.get_client.return_value = {"id": 1, "first_name": "John", "last_name": "Doe"}
        with patch("tutorcruncher_mcp.server.TutorCruncherClient", return_value=mock_client):
            result = await call_tool("get_client", {"id": 1})
            assert len(result) == 1
            data = json.loads(result[0].text)
            assert data["id"] == 1
            assert data["first_name"] == "John"


class TestListRecipients:
    """Tests for list_recipients tool."""

    @pytest.mark.asyncio
    async def test_list_recipients_returns_students(self, mock_env, mock_client):
        """list_recipients should return list of students."""
        mock_client.list_recipients.return_value = [
            {"id": 1, "first_name": "Jane", "last_name": "Student"}
        ]
        with patch("tutorcruncher_mcp.server.TutorCruncherClient", return_value=mock_client):
            result = await call_tool("list_recipients", {"limit": 50})
            assert len(result) == 1
            data = json.loads(result[0].text)
            assert isinstance(data, list)
            assert data[0]["first_name"] == "Jane"


class TestListContractors:
    """Tests for list_contractors tool."""

    @pytest.mark.asyncio
    async def test_list_contractors_returns_tutors(self, mock_env, mock_client):
        """list_contractors should return list of tutors."""
        mock_client.list_contractors.return_value = [
            {"id": 1, "first_name": "Tutor", "last_name": "Smith"}
        ]
        with patch("tutorcruncher_mcp.server.TutorCruncherClient", return_value=mock_client):
            result = await call_tool("list_contractors", {"limit": 50})
            assert len(result) == 1
            data = json.loads(result[0].text)
            assert isinstance(data, list)
            assert data[0]["first_name"] == "Tutor"


class TestListAppointments:
    """Tests for list_appointments tool."""

    @pytest.mark.asyncio
    async def test_list_appointments_returns_lessons(self, mock_env, mock_client):
        """list_appointments should return list of lessons."""
        mock_client.list_appointments.return_value = [
            {"id": 1, "service": 1, "start": "2024-01-01T09:00:00Z"}
        ]
        with patch("tutorcruncher_mcp.server.TutorCruncherClient", return_value=mock_client):
            result = await call_tool("list_appointments", {"limit": 50})
            assert len(result) == 1
            data = json.loads(result[0].text)
            assert isinstance(data, list)
            assert data[0]["id"] == 1

    @pytest.mark.asyncio
    async def test_list_appointments_with_date_filters(self, mock_env, mock_client):
        """list_appointments should pass date filters to the client."""
        mock_client.list_appointments.return_value = []
        with patch("tutorcruncher_mcp.server.TutorCruncherClient", return_value=mock_client):
            await call_tool(
                "list_appointments",
                {"start": "2024-01-01", "finish": "2024-01-31", "limit": 50},
            )
            mock_client.list_appointments.assert_called_once_with(
                start="2024-01-01", finish="2024-01-31", limit=50
            )


class TestCreateAppointment:
    """Tests for create_appointment tool."""

    @pytest.mark.asyncio
    async def test_create_appointment_blocked_without_write_env(self, mock_env, mock_client):
        """create_appointment should be blocked when TUTORCRUNCHER_ALLOW_WRITE is not set."""
        with patch("tutorcruncher_mcp.server.TutorCruncherClient", return_value=mock_client):
            result = await call_tool(
                "create_appointment",
                {"service": 1, "start": "2024-01-01T09:00:00Z", "finish": "2024-01-01T10:00:00Z"},
            )
            assert len(result) == 1
            data = json.loads(result[0].text)
            assert "error" in data
            assert "write" in data["error"].lower()

    @pytest.mark.asyncio
    async def test_create_appointment_succeeds_with_write_env(self, mock_env_with_write, mock_client):
        """create_appointment should succeed when TUTORCRUNCHER_ALLOW_WRITE is true."""
        mock_client.create_appointment.return_value = {"id": 1, "service": 1}
        with patch("tutorcruncher_mcp.server.TutorCruncherClient", return_value=mock_client):
            result = await call_tool(
                "create_appointment",
                {"service": 1, "start": "2024-01-01T09:00:00Z", "finish": "2024-01-01T10:00:00Z"},
            )
            assert len(result) == 1
            data = json.loads(result[0].text)
            assert data["id"] == 1


class TestListServices:
    """Tests for list_services tool."""

    @pytest.mark.asyncio
    async def test_list_services_returns_jobs(self, mock_env, mock_client):
        """list_services should return list of services."""
        mock_client.list_services.return_value = [
            {"id": 1, "name": "Math Tutoring", "rate": 50.0}
        ]
        with patch("tutorcruncher_mcp.server.TutorCruncherClient", return_value=mock_client):
            result = await call_tool("list_services", {"limit": 50})
            assert len(result) == 1
            data = json.loads(result[0].text)
            assert isinstance(data, list)
            assert data[0]["name"] == "Math Tutoring"


class TestCreateClient:
    """Tests for create_client tool."""

    @pytest.mark.asyncio
    async def test_create_client_blocked_without_write_env(self, mock_env, mock_client):
        """create_client should be blocked when TUTORCRUNCHER_ALLOW_WRITE is not set."""
        with patch("tutorcruncher_mcp.server.TutorCruncherClient", return_value=mock_client):
            result = await call_tool(
                "create_client",
                {"first_name": "John", "last_name": "Doe", "email": "john@example.com"},
            )
            assert len(result) == 1
            data = json.loads(result[0].text)
            assert "error" in data
            assert "write" in data["error"].lower()

    @pytest.mark.asyncio
    async def test_create_client_succeeds_with_write_env(self, mock_env_with_write, mock_client):
        """create_client should succeed when TUTORCRUNCHER_ALLOW_WRITE is true."""
        mock_client.create_client.return_value = {"id": 1, "first_name": "John", "last_name": "Doe"}
        with patch("tutorcruncher_mcp.server.TutorCruncherClient", return_value=mock_client):
            result = await call_tool(
                "create_client",
                {"first_name": "John", "last_name": "Doe", "email": "john@example.com"},
            )
            assert len(result) == 1
            data = json.loads(result[0].text)
            assert data["id"] == 1
            assert data["first_name"] == "John"


class TestAPIErrorHandling:
    """Tests for API error handling."""

    @pytest.mark.asyncio
    async def test_api_error_returns_structured_response(self, mock_env, mock_client):
        """API errors should return a structured error response with status."""
        from tutorcruncher_mcp.client import TutorCruncherAPIError

        mock_client.list_clients.side_effect = TutorCruncherAPIError(status_code=404, body="Not found")
        with patch("tutorcruncher_mcp.server.TutorCruncherClient", return_value=mock_client):
            result = await call_tool("list_clients", {"limit": 50})
            assert len(result) == 1
            data = json.loads(result[0].text)
            assert "error" in data
            assert data["status"] == 404

    @pytest.mark.asyncio
    async def test_unknown_tool_returns_error(self, mock_env, mock_client):
        """Unknown tool names should return an error."""
        with patch("tutorcruncher_mcp.server.TutorCruncherClient", return_value=mock_client):
            result = await call_tool("nonexistent_tool", {})
            assert len(result) == 1
            data = json.loads(result[0].text)
            assert "error" in data
