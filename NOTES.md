# Notes

## How to install and run it
Same as the README. On Windows, run `$env:PYTHONUTF8 = "1"` first so accented names don't break.

If you start Claude inside this folder, `/mcp` may show a second server named only `mvc` that failed. Disable it there, because Claude can mistake it for the plugin's server. The one that matters is `plugin:events-associate:mvc`.

## Key decisions and trade-offs
- **A person's latest email beats the doc, sheets and calendar.** The doc and calendar still listed Laura Mensah after she cancelled by email.
- **Unclear messages are flagged, not guessed.** Chloé Paquette's email says she is pulling out, but it reads like it came from a startup. The associate suggests checking with her.
- **The date is fixed to February 10, 2027** to match the sample data. It is set only in the session hook, so real use means changing one line.
- **The agent can draft emails but has no tool to send them.** `gmail_create_draft` only writes to `gmail/drafts/`. I enforced this in code because Claude can ignore an instruction, but it can't use a tool that doesn't exist. Claude Code's own file and terminal tools could still get around this, so I plan to block that next.
## Where it fails, and how you know
I asked "Who are our judges tomorrow?" and compared each answer with a list checked against every source. 21 people said yes.

| Test | Judges found |
|---|---|
| No skill, MCP server not working | 19 of 21 |
| With skill, MCP server not working | 21 of 21 |
| With skill and MCP server working | 21 of 21 |

- **What it missed at first:** Maude Dubois and Catherine Desjardins, who replied from personal Gmail accounts in new threads. I added a rule to search for every person by full name.
- **Server crash on Windows:** the `tzdata` package was missing, so in the first two tests Claude read the files directly. I added it to `mcp/server.py`.
- **It still makes mistakes in the extra details.** In the last test it said nobody answered Léo on Slack, but Priya had. It also said the venue was over capacity without checking whether the judges were already in the guest count.
- **Each test is one run,** so I still need evals to show it works reliably.

## What I would do with another week