# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp>=2.3,<3"]
# ///
"""YOU WRITE THIS: the MCP server. These tools are the associate's hands.

Every tool the agent uses to read or change the workspace lives here.
The workspace is shaped like Gmail, Slack, Google Calendar and Google Drive exports (see README).
One example tool is wired up so you can see the plumbing work. Keep it, change it, or delete it.
"""
import json
import os
from pathlib import Path

from mcp.server import MCPServer

WORKSPACE = Path(os.environ.get("MVC_WORKSPACE", Path(__file__).resolve().parent.parent / "workspace"))
mcp = MCPServer("mvc")


@mcp.tool()
def list_calendar_events() -> list[dict]:
    """Example tool: every event on the MVC Events calendar."""
    items = json.loads((WORKSPACE / "calendar" / "events.json").read_text(encoding="utf-8"))["items"]
    return [{"summary": e["summary"], "start": e["start"]["dateTime"], "end": e["end"]["dateTime"],
             "location": e.get("location", "")} for e in items]


# TODO: your tools.


if __name__ == "__main__":
    mcp.run()
