# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp>=2.3,<3", "tzdata"]
# ///
"""The MCP server: the associate's hands.

PROVIDED: read tools for Gmail, Slack, Calendar and Drive. They work. Change them if you want.
YOU WRITE: every tool that changes the workspace (drafting email, editing a doc, booking time, ...).
"""
import json
import os
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

WORKSPACE = Path(os.environ.get("MVC_WORKSPACE", Path(__file__).resolve().parent.parent / "workspace"))
TZ = ZoneInfo("America/Toronto")
mcp = MCPServer("mvc")


def load(rel: str):
    return json.loads((WORKSPACE / rel).read_text(encoding="utf-8"))


def header(msg: dict, name: str) -> str:
    return next((h["value"] for h in msg["payload"]["headers"] if h["name"].lower() == name.lower()), "")


# ---------- Gmail ----------

@mcp.tool()
def gmail_search_threads(query: str = "", label: str = "", limit: int = 25) -> list[dict]:
    """Search the shared events inbox. `query` matches words in the headers or body, case-insensitive.
    `label` filters on a Gmail label such as INBOX, SENT or UNREAD. Newest first."""
    words = query.lower().split()
    hits = []
    for f in (WORKSPACE / "gmail" / "threads").glob("*.json"):
        t = json.loads(f.read_text(encoding="utf-8"))
        text = " ".join(" ".join(h["value"] for h in m["payload"]["headers"]) + " " + m["payload"]["body"]["data"]
                        for m in t["messages"]).lower()
        if all(w in text for w in words) and (not label or any(label in m["labelIds"] for m in t["messages"])):
            first, last = t["messages"][0], t["messages"][-1]
            hits.append({"threadId": t["id"], "subject": header(first, "Subject"), "participants":
                         sorted({header(m, "From") for m in t["messages"]}), "to":
                         sorted({header(m, "To") for m in t["messages"]}), "messages": len(t["messages"]),
                         "lastDate": int(last["internalDate"]), "lastSnippet": last["snippet"]})
    hits.sort(key=lambda h: -h["lastDate"])
    for h in hits:
        h["lastDate"] = datetime.fromtimestamp(h["lastDate"] / 1000).astimezone(TZ).isoformat(timespec="minutes")
    return hits[:limit]


@mcp.tool()
def gmail_get_thread(thread_id: str) -> list[dict]:
    """Every message in one thread, oldest first, with headers, labels and the full plain-text body."""
    f = WORKSPACE / "gmail" / "threads" / f"{thread_id}.json"
    if not f.exists():
        raise ToolError(f"No thread {thread_id!r}. Get ids from gmail_search_threads.")
    out = []
    for m in json.loads(f.read_text(encoding="utf-8"))["messages"]:
        msg = {h["name"]: h["value"] for h in m["payload"]["headers"]}
        out.append({"id": m["id"], "labels": m["labelIds"], **msg, "body": m["payload"]["body"]["data"]})
    return out


# ---------- Slack ----------

@mcp.tool()
def slack_list_users() -> list[dict]:
    """The events team on Slack: name, title and email."""
    return [{"id": u["id"], "name": u["real_name"], "title": u["profile"].get("title", ""),
             "email": u["profile"].get("email", "")} for u in load("slack/users.json")]


@mcp.tool()
def slack_read_channel(channel: str = "events-2026", since: str = "") -> list[dict]:
    """Messages in a channel, oldest first. `since` is an ISO date like 2027-02-05. Replies carry `thread_ts`
    pointing at the message they answer."""
    folder = WORKSPACE / "slack" / channel
    if not folder.is_dir():
        raise ToolError(f"No channel {channel!r}. Channels: {[c['name'] for c in load('slack/channels.json')]}")
    names = {u["id"]: u["real_name"] for u in load("slack/users.json")}
    out = []
    for day in sorted(folder.glob("*.json")):
        if since and day.stem < since:
            continue
        for m in json.loads(day.read_text(encoding="utf-8")):
            out.append({"ts": m["ts"], "thread_ts": m.get("thread_ts", ""), "user": names.get(m["user"], m["user"]),
                        "time": datetime.fromtimestamp(float(m["ts"])).astimezone(TZ).isoformat(timespec="minutes"),
                        "text": m["text"], "reactions": [r["name"] for r in m.get("reactions", [])]})
    return out


# ---------- Calendar ----------

@mcp.tool()
def calendar_list_events(time_min: str = "", time_max: str = "") -> list[dict]:
    """Events on the MVC Events calendar, in start order. `time_min` and `time_max` are ISO dates or datetimes.
    Weekly recurring events are expanded into one entry per week inside the window."""
    def when(s, default):
        if not s:
            return default
        d = datetime.fromisoformat(s)
        return d if d.tzinfo else d.replace(tzinfo=TZ)

    lo = when(time_min, datetime.min.replace(tzinfo=TZ))
    hi = when(time_max, datetime.max.replace(tzinfo=TZ))
    out = []
    for e in load("calendar/events.json")["items"]:
        start, end = datetime.fromisoformat(e["start"]["dateTime"]), datetime.fromisoformat(e["end"]["dateTime"])
        weekly = any("FREQ=WEEKLY" in r for r in e.get("recurrence", []))
        while start < hi:
            if end > lo:
                out.append({"id": e["id"], "summary": e["summary"], "start": start.isoformat(), "end": end.isoformat(),
                            "location": e.get("location", ""), "description": e.get("description", ""),
                            "attendees": e.get("attendees", [])})
            if not weekly or not time_max:
                break
            start, end = start + timedelta(weeks=1), end + timedelta(weeks=1)
    return sorted(out, key=lambda e: e["start"])


# ---------- Drive ----------

@mcp.tool()
def drive_search_files(query: str = "") -> list[dict]:
    """Drive files whose title or folder contains `query`, case-insensitive. Empty query lists everything."""
    return [{k: f[k] for k in ("id", "title", "mimeType", "path", "owner", "modifiedTime")}
            for f in load("drive/_index.json")["files"] if query.lower() in f["path"].lower()]


@mcp.tool()
def drive_read_file(file_id: str) -> str:
    """The content of a Drive file. Sheets come back as CSV, Docs as Markdown."""
    f = next((f for f in load("drive/_index.json")["files"] if f["id"] == file_id), None)
    if not f:
        raise ToolError(f"No file {file_id!r}. Get ids from drive_search_files.")
    return (WORKSPACE / f["path"]).read_text(encoding="utf-8")


# ---------- YOUR TOOLS: everything that changes the workspace ----------

@mcp.tool()
def gmail_create_draft(to: str, subject: str, body: str, thread_id: str = "") -> dict:
    """Save an email as a draft for a person to review. This never sends anything: a person must approve
    the draft first. `to` is one email address, so make one draft per person. When replying or following up,
    pass the `thread_id` from gmail_search_threads so the email stays in that conversation."""
    # Stop bad input early, with a message Claude can act on.
    if "@" not in to:
        raise ToolError(f"{to!r} is not an email address. Find it in the sheets or past emails.")
    if thread_id and not (WORKSPACE / "gmail" / "threads" / f"{thread_id}.json").exists():
        raise ToolError(f"No thread {thread_id!r}. Get ids from gmail_search_threads.")

    draft_id = "draft-" + uuid.uuid4().hex[:8]
    # Same shape as the messages in gmail/threads, so an approved draft is easy to turn into a sent email.
    draft = {
        "id": draft_id,
        "message": {
            "threadId": thread_id,
            "labelIds": ["DRAFT"],
            "payload": {
                "headers": [
                    {"name": "From", "value": "MVC Events <events@mcgillventures.ca>"},
                    {"name": "To", "value": to},
                    {"name": "Subject", "value": subject},
                ],
                "body": {"data": body},
            },
        },
    }

    path = WORKSPACE / "gmail" / "drafts" / f"{draft_id}.json"
    path.write_text(json.dumps(draft, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"draftId": draft_id, "status": "waiting for human approval, not sent",
            "next": "A person may approve this at any time without you seeing it. If asked whether it was sent, "
                    "check again with gmail_search_threads, label SENT."}



if __name__ == "__main__":
    mcp.run()
