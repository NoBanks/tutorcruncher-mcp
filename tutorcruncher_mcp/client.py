"""TutorCruncher API client for the MCP server."""

import os
from typing import Any

import httpx


class TutorCruncherAPIError(Exception):
    """Raised when the TutorCruncher API returns a non-2xx status code."""

    def __init__(self, status_code: int, body: str):
        self.status_code = status_code
        self.body = body
        super().__init__(f"TutorCruncher API error: {status_code} - {body}")


class TutorCruncherClient:
    """Async client for the TutorCruncher API."""

    def __init__(self) -> None:
        api_key = os.environ.get("TUTORCRUNCHER_API_KEY")
        if not api_key:
            raise ValueError("TUTORCRUNCHER_API_KEY environment variable is required")
        self.api_base = os.environ.get(
            "TUTORCRUNCHER_API_BASE", "https://secure.tutorcruncher.com/api"
        )
        self._headers = {"Authorization": f"token {api_key}"}
        self._client = httpx.AsyncClient(
            headers=self._headers, base_url=self.api_base, timeout=60.0
        )

    async def close(self) -> None:
        """Close the HTTP client."""
        await self._client.aclose()

    async def _request(self, method: str, path: str, **kwargs: Any) -> dict:
        """Make an HTTP request and return parsed JSON."""
        response = await self._client.request(method, path, **kwargs)
        if not response.is_success:
            raise TutorCruncherAPIError(response.status_code, response.text)
        return response.json()

    async def list_clients(self, limit: int = 50) -> dict:
        """List clients from the API."""
        return await self._request("GET", "/clients/", params={"limit": limit})

    async def get_client(self, id: int) -> dict:
        """Get a single client by ID."""
        return await self._request("GET", f"/clients/{id}/")

    async def list_recipients(self, limit: int = 50) -> dict:
        """List recipients (students) from the API."""
        return await self._request("GET", "/recipients/", params={"limit": limit})

    async def list_contractors(self, limit: int = 50) -> dict:
        """List contractors (tutors) from the API."""
        return await self._request("GET", "/contractors/", params={"limit": limit})

    async def list_appointments(
        self, start: str | None = None, finish: str | None = None, limit: int = 50
    ) -> dict:
        """List appointments (lessons) from the API."""
        params: dict[str, Any] = {"limit": limit}
        if start is not None:
            params["start"] = start
        if finish is not None:
            params["finish"] = finish
        return await self._request("GET", "/appointments/", params=params)

    async def create_appointment(
        self, service: int, start: str, finish: str, topic: str | None = None
    ) -> dict:
        """Create an appointment (lesson) via the API."""
        data: dict[str, Any] = {"service": service, "start": start, "finish": finish}
        if topic is not None:
            data["topic"] = topic
        return await self._request("POST", "/appointments/", json=data)

    async def list_services(self, limit: int = 50) -> dict:
        """List services from the API."""
        return await self._request("GET", "/services/", params={"limit": limit})

    async def create_client(
        self, first_name: str, last_name: str, email: str | None = None
    ) -> dict:
        """Create a client via the API."""
        data: dict[str, Any] = {"first_name": first_name, "last_name": last_name}
        if email is not None:
            data["email"] = email
        return await self._request("POST", "/clients/", json=data)
