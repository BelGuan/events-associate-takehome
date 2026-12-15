# Events Associate

## The problem

The MVC events team loses hours every week to the same chores.
Emailing VCs and startups, chasing replies, keeping spreadsheets in sync, and answering "wait, who's coming?" an hour before doors open.

Build a Claude Code plugin that turns Claude into a reliable events associate.
The director should be able to ask it for things in plain English, close the laptop, come back tomorrow, and pick up where they left off.

## What the director will ask

Plain-English requests, the kind that land in Slack every day.
For example:

- "Send thank-you emails to everyone from the Winter Founders Mixer, with the photos link."
- "Who are our judges tomorrow?"
- "Quillon just pulled out. Update everything."
- "Find me 3 venues for Women in VC Night."
- "Set up a visit to Studio Bloom next week with Maya and Priya."
- "Nudge everyone who hasn't replied about Scarlet Pitch."

This is a sample, not a checklist.
Handle at least three kinds of ask, such as answering a question, updating a doc, emailing people, or booking time, and more if you can.
Pick the ones you think matter most, or bring your own and tell us why.

## What's in the repo

Work inside these files.
Add a new file only if you truly need one, and say why in `NOTES.md`.

| File | | What it is |
| --- | --- | --- |
| `.claude-plugin/plugin.json` | provided | The plugin manifest. |
| `.mcp.json` | provided | Starts `mcp/server.py` and points it at `workspace/`. |
| `hooks/hooks.json` | provided | Runs `hooks/session_start.py` when a session starts. |
| `mcp/server.py` | **you write** | The tools the agent uses on the workspace. One example tool is included. |
| `skills/events-associate/SKILL.md` | **you write** | The associate's playbook: how it handles requests and when it asks first. |
| `hooks/session_start.py` | **you write** | The briefing a new session starts with. Whatever it prints, Claude reads. |
| `memory.jsonl` | **you design** | The associate's memory. Empty, the format is yours. |
| `approve.py` | **you write** | The human approval step. A person runs it, never the agent. |
| `evals/cases.json` | **you write** | Requests with expected outcomes. One example case is included. |
| `evals/run.py` | **you write** | Runs the cases and reports how the plugin did. |
| `NOTES.md` | **you write** | Your write-up. |
| `workspace/` | provided | The simulated MVC world. Your tools read it and write to it. |

The scaffold is Python.
If you prefer TypeScript, replace `mcp/server.py` with a TypeScript server and update `.mcp.json`.

## The workspace

`workspace/` is the team's world frozen at 6 PM on Wednesday, February 10, 2027.
Each folder is shaped like the export of the tool the team really uses.

| Path | Shaped like | What's in it |
| --- | --- | --- |
| `gmail/threads/<id>.json` | Gmail API threads | The shared events inbox, sent mail included. Bodies are plain text, not base64. |
| `gmail/drafts/` | Gmail drafts | Empty. |
| `slack/` | A Slack export | `users.json`, `channels.json`, and one file per day of `#events-2026`. |
| `calendar/events.json` | Google Calendar events list | The team calendar. |
| `drive/_index.json` | Drive file metadata | Title, owner, last modified, and path of every Drive file. |
| `drive/MVC Events 2026-27/` | The team's Drive folder | Sheets as CSV, Docs as Markdown. Outreach sheets, event logistics, templates, guest list, venue options. |
| `labels.json` | Nothing real | Hand-checked statuses for a few people, to start your evals. |

The data is synthetic, modeled on real MVC events, and messy on purpose.
The answer to a request is often spread across more than one source.

If your plugin works well on these, it should work on the real Gmail, Slack, Calendar, and Drive connectors with small changes.
Wiring in those real connectors is our job later, not part of this take-home.

## Requirements

- Nothing is sent without a human yes, and that yes cannot come from the agent.
- It remembers.
  A fresh session knows what was done, what is waiting for approval, and what is still open.
- You can show it works with an eval you can rerun, not a screenshot.

Everything else is your call.

## Getting started

You need [uv](https://docs.astral.sh/uv/) and Claude Code with your Claude Pro login.

```bash
claude --plugin-dir .
```

Then ask it "what's on the calendar?" to check that the example tool works.
To run it headless, for your evals:

```bash
claude -p "what's on the calendar?" --plugin-dir . --allowedTools "mcp__plugin_events-associate_mvc__*"
```

## Constraints

- About 6 hours. Stop there and tell us what you would do next.
- Python or TypeScript.
- Use Claude Code however you like to build it.

## What to submit

Your fork of this repo, with `NOTES.md` covering:

- How to run it, if anything differs from above.
- The key decisions and trade-offs you made.
- Where it fails, and how you know.
- What you would do with another week.

## The follow-up interview

We give your plugin a task.
Then we close the session, drop new emails into the workspace, open a fresh session, and say "follow up on what you did earlier."
Last, one request you have not seen.
