# AI appendix (AI policy Level 1 — allowed, with disclosure)

## Tool

Claude (Anthropic), claude.ai, December 2026.

## Prompts used

1. "помоги мне с выполнением этого задания" + the SIS 4 handout as an attached file.
2. TODO: add any other prompts you used.

## What the AI produced (raw output)

- First versions of `target.py` changes, `locustfile.py`, `run_all.py`,
  `analyze.py`, `env_info.py`, `README.md`, `PREDICTION.md`, the `REPORT.md`
  template and this file.
- The prediction calculation in `PREDICTION.md` (capacity 200 req/s, knee ~210 users).
- Raw chat log: TODO — export the chat and add it as `ai_chat_log.md`, or paste a link.

## What I changed and why

TODO — be honest and specific, for example:
- "I checked the capacity calculation by hand: 9 × 30 + 230 = 500 ms per 10 requests → 50 ms."
- "I changed … because …"

## How I checked the numbers

The handout warns that AI reads percentile data badly. So:
- every number in the results table comes from Locust's CSV through `analyze.py`,
  one run per load level — no averaging of percentiles across runs or endpoints;
- I compared the tables with the raw CSV files in `results/` by hand. TODO: confirm.
