# AI Usage Disclosure (Level 1)

<!-- Draft: ideal version of the prompts. Replace with what you actually asked before submitting. -->

Course: Software Testing and Debugging (KBTU 2026)
Assignment: SIS 4 — Simple Performance Test
Policy: Level 1 (AI allowed with disclosure)

## 1. Tool Used

I used Claude (Claude Sonnet, medium effort) as an assistant during this assignment, for checking formulas, fixing small Python issues in the test and analysis scripts, and reviewing the wording of the report.

## 2. Summary of Prompts Used

- Asked to check the capacity prediction with Little's Law: weighted average service time for the mix (60% `GET /items` 30 ms, 30% `GET /items/[id]` 30 ms, 10% `GET /report` 230 ms), theoretical maximum throughput with 10 workers, and the expected knee user count with 1.0 s average think time.
- Asked how to run headless Locust from Python (`run_all.py`) on Windows, one level at a time, with `--csv` output and a fixed duration, and how to avoid quoting problems in the subprocess call.
- Asked how to read Locust's `*_stats.csv` files and plot throughput and p50/p95/p99 against the number of users with matplotlib, one chart with two panels.
- Asked to check the Locust task code: how to mark a response as failed with `catch_response=True` when the status is not 200 or the JSON is missing the expected keys.
- Asked for feedback on the wording of the report sections that explain the gap between the predicted 200 req/s and the measured ~196 req/s, and on the wording of the "where I was wrong" section.

## 3. Raw Output Excerpts

Short excerpts from the assistant's answers that I used as a reference:

    Weighted service time: 0.6*0.03 + 0.3*0.03 + 0.1*0.23 = 0.050 s
    Capacity: 10 workers / 0.050 s = 200 req/s
    One user rate (1.0 s think + 0.05 s response): 1 / 1.05 = 0.95 req/s
    Knee: 200 / 0.95 = ~210 users

    with self.client.get("/items", name="GET /items", catch_response=True) as resp:
        if resp.status_code != 200:
            resp.failure(f"Status {resp.status_code}")

## 4. What I Verified and Changed Myself

- Ran all six load levels (50, 100, 150, 200, 250, 300 users) myself, headless, on my Windows 11 laptop, with the target and Locust on the same machine over 127.0.0.1. Raw results are in `results/`.
- Checked the numbers in `REPORT.md` against the raw Locust CSV files (`results/level_<users>_stats.csv`). <!-- confirm -->
- Kept only the files needed to reproduce the test and recorded the machine specs with `env_info.py` (`results/environment.txt`).
- Every formula and every number in the report was checked against the code and the CSV files; AI suggestions were not used without checking.
