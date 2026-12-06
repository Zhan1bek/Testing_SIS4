# SIS 4 — Performance test report

Мырзаханов Жәнібек · Software Testing and Debugging · KBTU 2026

<!-- Fill every TODO from YOUR run. Numbers come from results/summary.md.
     Remove these comments before you submit. -->

## 1. Target

`target.py` — a small Python HTTP server on 127.0.0.1:8000 (based on the class target).

What I changed and why:

- **10 workers** instead of 5 — a bigger pool, so the knee is at a higher load.
- **Three endpoints** with different costs: `GET /items` (30 ms), `GET /items/<id>` (30 ms),
  `GET /report` (230 ms). The report is deliberately slow. All three share one pool
  of 10 workers, like endpoints in a real app share one thread pool or DB pool.
- **1000 items in memory**, so the data volume is fixed and known.
- **Listen backlog 128** instead of Python's default 5. In a pilot run with 5, the burst
  of new connections during ramp-up overflowed this queue, and some requests waited
  about 1 s for a TCP retry. That added 1–3 s tails which had nothing to do with the
  workers. TODO: keep this sentence only if you also saw it, or re-run with
  `LISTEN_BACKLOG = 5` and report your own numbers.

## 2. Workload model

| Operation | Share | Work time |
|---|---|---|
| `GET /items` (list) | 60% | 30 ms |
| `GET /items/[id]` (detail, random id 1–1000) | 30% | 30 ms |
| `GET /report` | 10% | 230 ms |

Think time: random 0.5–1.5 s (1.0 s on average).

Where the mix came from: **I assumed it**, because this toy app has no analytics.
The idea: most users browse the list, some open an item, few open a heavy report.

## 3. Performance requirement

> With **150** concurrent users on **GET /items**: p95 under **100 ms**, p99 under
> **200 ms**, error rate under **1%**, sustained for **60 s**, on **one laptop
> (target and Locust on the same machine, 127.0.0.1)** with **1000 items in memory,
> 20 items per page**.

Result: TODO PASS / FAIL — p95 = TODO ms, p99 = TODO ms, errors = TODO %
(from the `GET /items` table, 150 users).

I judge it on `GET /items` only, not on all requests together: 10% of all requests are
slow reports (230 ms), so the aggregated p95 is ~230 ms even with no load at all.
<!-- Check this in your aggregated table, 50 users row. -->

## 4. Load test

Tool: Locust TODO-version, headless. Six levels: 50, 100, 150, 200, 250, 300 users.
Each level is a separate run: 5 s ramp-up (not measured, `--reset-stats`), then 60 s
measured, 10 s pause before the next level. Machine:

```
TODO: paste results/environment.txt here
```

TODO: write what else was running on the laptop (browser, IDE, …) and whether it was on
power or battery.

## 5. Results

<!-- Paste the tables from results/summary.md. Do not change any number by hand. -->

### All requests (aggregated)

TODO

**Offered load** = what the users would send if the server never made them wait
(users ÷ 1.05 s). **Throughput** = what the server actually completed. When throughput
stops following the offered load, the server is saturated.

### GET /items

TODO

### GET /report

TODO

![Throughput and p95 vs users](results/chart.png)

## 6. Prediction and the gap

The prediction is in [PREDICTION.md](PREDICTION.md). It was committed before the first
run (commit TODO-hash, TODO-date).

| | Predicted | Measured |
|---|---|---|
| Capacity | 200 req/s | TODO req/s (highest throughput, TODO users) |
| Per user | 0.95 req/s | TODO (throughput ÷ users at 50 users) |
| Knee | ~210 users | TODO users |

How close: TODO.

Why the measured capacity is below 200 req/s:
<!-- Choose the reasons YOUR data supports. Ideas to check:
 1. Real work time is longer than time.sleep(): look at GET /items p50 at 50 users
    (30 ms in code — what do you see?). Put the measured numbers into the
    capacity formula again: (9 × measured_fast + measured_report) / 10 = new average,
    10 ÷ new average = new capacity. Is it closer to what you measured?
 2. HTTP and JSON work, thread switching — not inside the semaphore, but it uses CPU.
 3. Locust runs on the same CPU as the target and takes CPU time from it.
 4. Queueing starts before the knee: look at GET /items p95 at 150 and 200 users.
    Requests arrive at random moments, so sometimes 10+ arrive together and wait.
 5. The slow /report holds a worker for 230 ms; fast requests wait behind it. -->

TODO

Where I was wrong: TODO (be honest — this is graded higher than being right).

## 7. Conclusion

The knee is at about **TODO users** (TODO req/s): TODO one sentence with the data that
shows it (throughput stops growing, p95 jumps from … to …).

If this were a real system, next I would investigate:
<!-- Pick 1–2 and make them concrete. Ideas:
 - /report: it is 10% of requests but takes ~half of the worker time
   (1 × 230 ms vs 9 × 30 ms). Cache it or move it to a separate pool, then re-test.
 - Pool size: what limits WORKERS in a real app (DB connections, CPU)?
 - Run Locust on a different machine to remove its CPU effect.
 - Longer soak test (30+ min) at 150 users to check memory and stability. -->

TODO
