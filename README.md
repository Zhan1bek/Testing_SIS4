# SIS 4 — Simple performance test

Software Testing and Debugging · KBTU 2026 · Мырзаханов Жәнібек

A load test of a small local server (`target.py`) with Locust.
**Everything runs on 127.0.0.1 only.** Do not point this test at any other host.

## Files

| File | What it is |
|---|---|
| `target.py` | The system under test. Changed from the class version (see below). |
| `locustfile.py` | Workload model: 60% list, 30% detail, 10% slow report; think time 0.5–1.5 s |
| `run_all.py` | Runs the test at 6 load levels (50–300 users), 60 s each, headless |
| `analyze.py` | Builds the result tables and a chart from Locust's CSV files |
| `env_info.py` | Records the machine (OS, CPU, RAM, versions) to `results/environment.txt` |
| `PREDICTION.md` | My prediction, written and committed before the first run |
| `REPORT.md` | The report |
| `results/` | Raw Locust CSV files (`level_<users>_*`), `summary.md`, `chart.png`, `p95_by_endpoint.png`, `environment.txt`; `extra_backlog5_150_*` = extra run with listen backlog 5 |
| `AI_APPENDIX.md` | AI use disclosure |

## Changes to the class target

- `WORKERS`: 5 → 10
- One endpoint → three: `GET /items` (30 ms), `GET /items/<id>` (30 ms),
  `GET /report` (230 ms, deliberately slow). All share the same 10 workers.
- In-memory data: 1000 items, 20 per page.
- Listen backlog (queue for new TCP connections): Python default 5 → 128.
  With 5, the burst of new connections during ramp-up overflows the queue and
  some requests wait for a TCP retry (~1 s), which adds fake 1–3 s tails.

## How to run

Needs Python 3.10+.

```bash
pip install -r requirements.txt

# terminal 1
python3 target.py

# terminal 2
python3 run_all.py          # about 8 minutes: 6 levels × (65 s + 10 s pause)
python3 analyze.py          # writes results/summary.md and results/chart.png
```

Shorter check run: `python3 run_all.py --duration 20`.
Own levels: `python3 run_all.py --levels 50 100 200`.

Stop `target.py` with Ctrl+C when you are done.

## Test conditions

- Machine: see `results/environment.txt` (written automatically at each run)
- Target and Locust on the **same** machine, over 127.0.0.1
- Data: 1000 items in memory
- Load profile: 50, 100, 150, 200, 250, 300 users; ramp-up 5 s (not measured,
  `--reset-stats`), then 60 s measured at each level; 10 s pause between levels
- Each level is a separate Locust run, so the numbers of one level do not mix
  with another. In the official run the target was restarted before each level
  (`python3 run_all.py --levels <N>` once per level).
- Extra run: `LISTEN_BACKLOG = 5`, 150 users, 60 s, CSV prefix `results/extra_backlog5_150`:
  `locust -f locustfile.py --host http://127.0.0.1:8000 --headless --users 150 --spawn-rate 30 --run-time 65s --reset-stats --csv results/extra_backlog5_150`
