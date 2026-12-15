# Events Associate

## The problem

The MVC events team loses hours every week to the same chores.
Emailing VCs and startups, chasing replies, keeping three spreadsheets in sync, and answering "wait, who's coming?" an hour before doors open.

Build a Claude Code plugin that turns Claude into a reliable events associate.
The director should be able to ask it for things in plain English, close the laptop, come back tomorrow, and pick up where they left off.

## The workspace

`workspace/` is the team's world on the evening of Wednesday, February 10, 2027.

- `events.json`: three events. One just happened, one is tomorrow, one is being planned.
- `contacts/`: three outreach sheets, one per associate. No two share a format.
- `inbox.json`: the shared events inbox, including what the team sent.
- `attendees/`, `venues.csv`, `run_of_show/`: what the requests below need.
- `labels.json`: hand-checked statuses for a few people, to get your evals started.

It is synthetic, modeled on real MVC events, and messy on purpose.
Treat it as the only world that exists: no real Gmail, Sheets, or Slack.

## What the director will ask

- "Send thank-you emails to everyone from the Winter Founders Mixer, with the photos link."
- "Who are our judges tomorrow?"
- "Quillon just pulled out. Update everything."
- "Find me 3 venues for Women in VC Night."
- "Nudge everyone who hasn't replied about Scarlet Pitch."

Pick at least three.
Three done well beat five done badly.

## Requirements

- It ships as a Claude Code plugin, with whatever mix of MCP tools, skills, and hooks you think it needs.
- Nothing is sent without a human yes, and that yes cannot come from the agent itself.
  "Sent" just means written to the workspace.
- It remembers.
  A fresh session knows what was done, what is waiting for approval, and what is still open.
- You can show it works with an eval you can rerun, not a screenshot.

Everything else is your call.
If you think the director should be asking for something else, build that and tell us why.

## Constraints

- About 6 hours. Stop there and tell us what you would do next.
- Python or TypeScript.
- Claude Pro is enough. Claude Code is both how you build it and the agent that runs it.
  `claude -p` runs it headless for your evals.

## What to submit

A git repo with your plugin and a `NOTES.md` that covers:

- How to install and run it.
- The key decisions and trade-offs you made.
- Where it fails, and how you know.
- What you would do with another week.

## The follow-up interview

We install your plugin and give it a task.
Then we close the session, drop in new emails, open a fresh session, and say "follow up on what you did earlier."
Last, one request you have not seen.
