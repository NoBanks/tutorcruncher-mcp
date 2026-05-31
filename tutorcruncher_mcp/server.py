"""TutorCruncher MCP Server implementation."""

import json
import os
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .client import TutorCruncherClient, TutorCruncherAPIError
from .schemas import (
    ListClientsInput,
    GetClientInput,
    ListRecipientsInput,
    ListContractorsInput,
    ListAppointmentsInput,
    CreateAppointmentInput,
    ListServicesInput,
    CreateClientInput,
)

app = Server("tutorcruncher-mcp")


def _check_write_enabled() -> tuple[bool, str | None]:
    """Check if write operations are enabled via environment variable."""
    allow_write = os.environ.get("TUTORCRUNCHER_ALLOW_WRITE", "false").lower()
    if allow_write != "true":
        return False, json.dumps({"error": "Write operations are disabled. Set TUTORCRUNCHER_ALLOW_WRITE=true to enable."})
    return True, None


@app.list_tools()
async def list_tools() -> list[Tool]:
    """Return the list of available tools."""
    return [
        Tool(
            name="list_clients",
            description="List all clients from TutorCruncher. Returns client records with id, first_name, last_name, email, and other fields.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of clients to return (1-100, default 50)",
                        "minimum": 1,
                        "maximum": 100,
                        "default": 50,
                    }
                },
            },
        ),
        Tool(
            name="get_client",
            description="Get a specific client by ID from TutorCruncher. Returns the full client record.",
            inputSchema={
                "type": "object",
                "required": ["id"],
                "properties": {
                    "id": {
                        "type": "integer",
                        "description": "The unique ID of the client",
                    }
                },
            },
        ),
        Tool(
            name="list_recipients",
            description="List all recipients (students) from TutorCruncher. Returns student records with id, first_name, last_name, email, and other fields.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of recipients to return (1-100, default 50)",
                        "minimum": 1,
                        "maximum": 100,
                        "default": 50,
                    }
                },
            },
        ),
        Tool(
            name="list_contractors",
            description="List all contractors (tutors) from TutorCruncher. Returns tutor records with id, first_name, last_name, email, and other fields.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of contractors to return (1-100, default 50)",
                        "minimum": 1,
                        "maximum": 100,
                        "default": 50,
                    }
                },
            },
        ),
        Tool(
            name="list_appointments",
            description="List all appointments (lessons) from TutorCruncher. Returns lesson records with id, service, start, finish, tutor, recipient, and other fields.",
            inputSchema={
                "type": "object",
                "properties": {
                    "start": {
                        "type": "string",
                        "description": "Filter appointments starting from this datetime (ISO 8601 format)",
                    },
                    "finish": {
                        "type": "string",
                        "description": "Filter appointments ending before this datetime (ISO 8601 format)",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of appointments to return (1-100, default 50)",
                        "minimum": 1,
                        "maximum": 100,
                        "default": 50,
                    },
                },
            },
        ),
        Tool(
            name="create_appointment",
            description="Create a new appointment (lesson) in TutorCruncher. Requires TUTORCRUNCHER_ALLOW_WRITE=true environment variable.",
            inputSchema={
                "type": "object",
                "required": ["service", "start", "finish"],
                "properties": {
                    "service": {
                        "type": "integer",
                        "description": "The ID of the service for this appointment",
                    },
                    "start": {
                        "type": "string",
                        "description": "Start datetime for the appointment (ISO 8601 format)",
                    },
                    "finish": {
                        "type": "string",
                        "description": "End datetime for the appointment (ISO 8601 format)",
                    },
                    "topic": {
                        "type": "string",
                        "description": "Optional topic or subject for the lesson",
                    },
                },
            },
        ),
        Tool(
            name="list_services",
            description="List all services from TutorCruncher. Returns service records with id, name, rate, and other fields.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of services to return (1-100, default 50)",
                        "minimum": 1,
                        "maximum": 100,
                        "default": 50,
                    }
                },
            },
        ),
        Tool(
            name="create_client",
            description="Create a new client in TutorCruncher. Requires TUTORCRUNCHER_ALLOW_WRITE=true environment variable.",
            inputSchema={
                "type": "object",
                "required": ["first_name", "last_name"],
                "properties": {
                    "first_name": {
                        "type": "string",
                        "description": "First name of the client",
                    },
                    "last_name": {
                        "type": "string",
                        "description": "Last name of the client",
                    },
                    "email": {
                        "type": "string",
                        "description": "Email address of the client (optional)",
                    },
                },
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls from the MCP client."""
    try:
        return await _dispatch(name, arguments)
    except TutorCruncherAPIError as e:
        return [TextContent(type="text", text=json.dumps({"error": str(e), "status": e.status_code}))]
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": str(e)}))]


async def _dispatch(name: str, arguments: Any) -> list[TextContent]:
    """Dispatch a tool call to the client."""
    client = TutorCruncherClient()

    if name == "list_clients":
        input_data = ListClientsInput(**arguments)
        result = await client.list_clients(limit=input_data.limit)
        return [TextContent(type="text", text=json.dumps(result))]

    elif name == "get_client":
        input_data = GetClientInput(**arguments)
        result = await client.get_client(id=input_data.id)
        return [TextContent(type="text", text=json.dumps(result))]

    elif name == "list_recipients":
        input_data = ListRecipientsInput(**arguments)
        result = await client.list_recipients(limit=input_data.limit)
        return [TextContent(type="text", text=json.dumps(result))]

    elif name == "list_contractors":
        input_data = ListContractorsInput(**arguments)
        result = await client.list_contractors(limit=input_data.limit)
        return [TextContent(type="text", text=json.dumps(result))]

    elif name == "list_appointments":
        input_data = ListAppointmentsInput(**arguments)
        result = await client.list_appointments(
            start=input_data.start,
            finish=input_data.finish,
            limit=input_data.limit,
        )
        return [TextContent(type="text", text=json.dumps(result))]

    elif name == "create_appointment":
        write_enabled, error_response = _check_write_enabled()
        if not write_enabled:
            return [TextContent(type="text", text=error_response)]
        input_data = CreateAppointmentInput(**arguments)
        result = await client.create_appointment(
            service=input_data.service,
            start=input_data.start,
            finish=input_data.finish,
            topic=input_data.topic,
        )
        return [TextContent(type="text", text=json.dumps(result))]

    elif name == "list_services":
        input_data = ListServicesInput(**arguments)
        result = await client.list_services(limit=input_data.limit)
        return [TextContent(type="text", text=json.dumps(result))]

    elif name == "create_client":
        write_enabled, error_response = _check_write_enabled()
        if not write_enabled:
            return [TextContent(type="text", text=error_response)]
        input_data = CreateClientInput(**arguments)
        result = await client.create_client(
            first_name=input_data.first_name,
            last_name=input_data.last_name,
            email=input_data.email,
        )
        return [TextContent(type="text", text=json.dumps(result))]

    else:
        return [TextContent(type="text", text=json.dumps({"error": f"Unknown tool: {name}"}))]


async def main() -> None:
    """Main entry point for the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options(),
        )


def main_sync() -> None:
    """Synchronous entry point for the MCP server."""
    import asyncio
    asyncio.run(main())
