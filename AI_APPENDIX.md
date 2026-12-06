# AI appendix (AI policy Level 1 — allowed, with disclosure)

## Tool

Claude (Anthropic), claude.ai with access to my laptop through the Claude desktop app,
6 December 2026.

## Prompts used

1. "помоги мне с выполнением этого задания" + the SIS 4 handout as an attached file.
2. A request to put the project on my laptop, run the test there, push it to this
   repository and write the report in Google Docs.
3. TODO: add any other prompts you used.

## What the AI did (raw output)

- Wrote the first versions of all files: `target.py` changes, `locustfile.py`,
  `run_all.py`, `analyze.py`, `env_info.py`, `README.md`, `PREDICTION.md`,
  `REPORT.md` and this file.
- Wrote the prediction in `PREDICTION.md` (capacity 200 req/s, knee ~210 users).
- Ran a short **pilot run** (20 s per level) in its own cloud sandbox to check that the
  scripts work. The prediction text was written before the pilot results were seen and
  was not changed after them. The pilot showed the 1–3 s tails from the TCP backlog,
  so `LISTEN_BACKLOG = 128` was added to `target.py` before the official run.
  Pilot numbers are not used in the report.
- Ran the official test on my laptop (Linux VM in the Claude desktop app), 60 s per level,
  plus the extra backlog-5 run, and wrote the report text from the CSV results.
- Raw chat log: TODO — export the chat and add it as `ai_chat_log.md`, or paste a link.

## What I changed and why

TODO — be honest and specific, for example:
- "I checked the capacity calculation by hand: 9 × 30 + 230 = 500 ms per 10 requests → 50 ms."
- "I changed … because …"

## How the numbers were checked

The handout warns that AI reads percentile data badly. So:
- every number in the results tables comes from Locust's CSV through `analyze.py`,
  one run per load level — no averaging of percentiles across runs or endpoints;
- the tables in `REPORT.md` are copied from `results/summary.md` without changes;
- TODO: I compared some rows with the raw CSV files in `results/` by hand.
