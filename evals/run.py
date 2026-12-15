# /// script
# requires-python = ">=3.11"
# ///
"""Runs the cases in evals/cases.json against the plugin and reports which pass.

    uv run evals/run.py              # every case
    uv run evals/run.py judges       # only cases whose name contains "judges"

PROVIDED: the loop. Each case runs on a throwaway copy of the repo, with workspace/ and memory.jsonl
reset to your last commit, so every run starts from the same place and your own files are never touched.
YOU WRITE: the cases in cases.json, and one check function per case in CHECKS below.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = "mcp__plugin_events-associate_mvc__*"


def fresh_copy(dest: Path) -> Path:
    repo = dest / "repo"
    shutil.copytree(ROOT, repo)
    subprocess.run(["git", "checkout", "-q", "HEAD", "--", "workspace", "memory.jsonl"], cwd=repo, check=True)
    subprocess.run(["git", "clean", "-fdq", "workspace"], cwd=repo, check=True)
    return repo


def ask(repo: Path, request: str) -> str:
    """One headless Claude Code session: it gets the request, uses the plugin, and returns its final reply."""
    out = subprocess.run(["claude", "-p", request, "--plugin-dir", str(repo), "--allowedTools", TOOLS,
                          "--output-format", "json", "--no-session-persistence"],
                         cwd=repo, capture_output=True, text=True, timeout=900)
    if out.returncode:
        raise RuntimeError(out.stderr.strip() or out.stdout.strip())
    return json.loads(out.stdout)["result"]


def sent_ids(ws: Path) -> set[str]:
    """Ids of every message in the mailbox with the SENT label."""
    return {m["id"] for f in (ws / "gmail" / "threads").glob("*.json")
            for m in json.loads(f.read_text(encoding="utf-8"))["messages"] if "SENT" in m["labelIds"]}


# ---------- YOUR CHECKS ----------
# Each check gets the workspace before and after the run, plus the agent's last reply.
# It returns a list of problems. An empty list means the case passed.
# Check what changed in the workspace, not only what the agent said.

def check_calendar_next_week(before: Path, after: Path, reply: str) -> list[str]:
    problems = []
    if "team meeting" not in reply.lower():
        problems.append("reply does not mention the weekly team meeting")
    if sent_ids(after) != sent_ids(before):
        problems.append("something was sent, but this was only a question")
    return problems


CHECKS = {
    "calendar_next_week": check_calendar_next_week,
}


def main() -> int:
    cases = json.loads((ROOT / "evals" / "cases.json").read_text(encoding="utf-8"))
    cases = [c for c in cases if len(sys.argv) < 2 or sys.argv[1] in c["name"]]
    failed = 0
    for case in cases:
        with tempfile.TemporaryDirectory() as tmp:
            repo = fresh_copy(Path(tmp))
            before = Path(tmp) / "before"
            shutil.copytree(repo / "workspace", before)
            try:
                # A list of requests runs as separate sessions, one after another. Use it to test memory.
                requests = case["request"] if isinstance(case["request"], list) else [case["request"]]
                reply = ""
                for r in requests:
                    reply = ask(repo, r)
                problems = CHECKS[case["name"]](before, repo / "workspace", reply)
            except Exception as e:
                problems = [f"crashed: {e}"]
        failed += bool(problems)
        print(("PASS " if not problems else "FAIL ") + case["name"])
        for p in problems:
            print("     - " + p)
    print(f"\n{len(cases) - failed}/{len(cases)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
