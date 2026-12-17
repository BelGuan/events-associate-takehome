# /// script
# requires-python = ">=3.11"
# dependencies = ["tzdata"]
# ///
"""The human approval step. A person runs it in a terminal. The agent never does.

`uv run approve.py` shows each draft and asks what to do with it. Approving is the only way anything gets
"sent", which means written into workspace/gmail/threads with the SENT label.
"""
import json
import os
import sys
import uuid
from datetime import datetime, timedelta
from email.utils import format_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

GMAIL = Path(__file__).resolve().parent / "workspace" / "gmail"
DRAFTS = GMAIL / "drafts"
THREADS = GMAIL / "threads"

# The sample data is frozen at this moment. For real use, replace it with datetime.now(ZoneInfo("America/Toronto")).
NOW = datetime(2027, 2, 10, 18, 0, tzinfo=ZoneInfo("America/Toronto"))


def stop_if_not_a_person():
    """Claude Code sets CLAUDECODE for every command it runs, and those commands have no keyboard attached."""
    if os.environ.get("CLAUDECODE") or not sys.stdin.isatty():
        sys.exit("approve.py must be run by a person, in their own terminal.")


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, data: dict):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def header(message: dict, name: str) -> str:
    return next((h["value"] for h in message["payload"]["headers"] if h["name"] == name), "")


def show(text: str) -> str:
    """Make hidden control characters visible, so the person sees everything they are approving."""
    return "".join(c if c.isprintable() or c == "\n" else repr(c)[1:-1] for c in text)


def next_send_time() -> datetime:
    """One minute after the newest email, so sent mail always sorts after what it answers."""
    newest = max((int(m["internalDate"]) for f in THREADS.glob("*.json") for m in read(f)["messages"]), default=0)
    return max(NOW, datetime.fromtimestamp(newest / 1000, NOW.tzinfo)) + timedelta(minutes=1)


def send(draft: dict):
    """Write the approved draft into its thread, or into a new thread if it isn't a reply."""
    message = draft["message"]
    body = message["payload"]["body"]["data"]
    when = next_send_time()
    thread_id = message["threadId"] or uuid.uuid4().hex[:16]
    path = THREADS / f"{thread_id}.json"
    thread = read(path) if message["threadId"] else {"id": thread_id, "historyId": "9001", "messages": []}
    thread["messages"].append({
        "id": uuid.uuid4().hex[:16],
        "threadId": thread_id,
        "labelIds": ["SENT"],
        "snippet": " ".join(body.split())[:120],
        "internalDate": str(int(when.timestamp() * 1000)),
        "payload": {
            "mimeType": "text/plain",
            "headers": message["payload"]["headers"] + [{"name": "Date", "value": format_datetime(when)}],
            "body": {"data": body},
        },
    })
    write(path, thread)


def main():
    stop_if_not_a_person()
    paths = sorted(DRAFTS.glob("*.json"))
    if not paths:
        print("Nothing is waiting for approval.")
        return

    for number, path in enumerate(paths, 1):
        draft = read(path)
        message = draft["message"]
        print(f"\n===== Draft {number} of {len(paths)} =====")
        print("To:     ", show(header(message, "To")))
        print("Subject:", show(header(message, "Subject")))
        print("Type:   ", "reply in an existing thread" if message["threadId"] else "new email")
        print("\n" + show(message["payload"]["body"]["data"]) + "\n")

        answer = ""
        while answer not in ("a", "r", "s", "q"):
            answer = input("[a]pprove and send, [r]eject, [s]kip for now, [q]uit: ").strip().lower()
        if answer == "q":
            break
        if answer == "a":
            send(draft)
            path.unlink()
            print("Sent.")
        elif answer == "r":
            path.unlink()
            print("Rejected. Nothing was sent.")
        else:
            print("Skipped. Still waiting.")


if __name__ == "__main__":
    main()
