# SIS 4 — Performance test report

Мырзаханов Жәнібек · Software Testing and Debugging · KBTU 2026

## 1. Target

`target.py` — a small Python HTTP server on 127.0.0.1:8000, based on the class target.

What I changed and why:

- **10 workers** instead of 5 — a bigger pool, so the knee is at a higher load.
- **Three endpoints** with different costs: `GET /items` (30 ms), `GET /items/<id>` (30 ms),
  `GET /report` (230 ms). The report is deliberately slow. All three share one pool
  of 10 workers, like endpoints in a real app share one thread pool or one DB pool.
- **1000 items in memory**, so the data volume is fixed and known.
- **Listen backlog 128** instead of Python's default 5 (the queue for new TCP
  connections). The reason is in section 6.3.

## 2. Workload model

| Operation | Share | Work time in code |
|---|---|---|
| `GET /items` (list, 20 items) | 60% | 30 ms |
| `GET /items/[id]` (one item, random id 1–1000) | 30% | 30 ms |
| `GET /report` | 10% | 230 ms |

Think time: random 0.5–1.5 s (1.0 s on average).

Where the mix came from: **I assumed it**, because this toy app has no analytics.
The idea: most users browse the list, some open an item, few open a heavy report.

## 3. Performance requirement

> With **150** concurrent users on **GET /items**: p95 under **100 ms**, p99 under
> **200 ms**, error rate under **1%**, sustained for **60 s**, on **one laptop
> (target and Locust on the same machine, 127.0.0.1)** with **1000 items in memory,
> 20 items per page**.

**Result: PASS** — p95 = 57 ms, p99 = 99 ms, errors = 0.00% (5094 requests in 60 s).

I judge it on `GET /items` only, not on all requests together. 10% of all requests are
slow reports, so the aggregated p95 is 230 ms even at 50 users, when the server is
almost idle. An aggregated percentile here mixes two different operations and tells
nothing about either of them.

Note: p99 = 99 ms is already 3× the p99 at 100 users (49 ms). At 200 users the same
requirement fails (p95 = 220 ms). So 150 users is safe, but not with a big margin.

## 4. Load test and conditions

Tool: Locust 2.46.0, headless (`run_all.py`). Six load levels: 50, 100, 150, 200, 250,
300 users. Each level is a separate run with a fresh server: 5 s ramp-up (not measured,
`--reset-stats`), then **60 s measured**. Raw CSV files for every level are in `results/`.

Machine (`results/environment.txt`):

```
Host:     Windows laptop, 11th Gen Intel Core i7-11370H @ 3.30GHz
Runtime:  Linux VM inside the Claude desktop app on that laptop
          (Linux 6.8, 4 vCPU, 3.8 GB RAM visible to the VM)
Python:   3.10.12
Locust:   2.46.0
Target and load generator: same VM, 127.0.0.1
Date:     2026-12-06
```

Important limit of these conditions: the server and Locust run on the same 4 vCPUs.
A real test would put the load generator on a different machine.

## 5. Results

**Offered load** = what the users would send if the server never made them wait
(users ÷ 1.05 s). **Throughput** = what the server actually completed. When throughput
stops following the offered load, the server is saturated.

### All requests (aggregated)

| Users | Offered load (req/s) | Throughput (req/s) | Throughput / offered | p50 (ms) | p95 (ms) | p99 (ms) | Requests | Error rate |
|---|---|---|---|---|---|---|---|---|
| 50 | 47.6 | 47.7 | 100% | 33 | 230 | 230 | 2868 | 0.00% |
| 100 | 95.2 | 94.9 | 100% | 33 | 230 | 230 | 5684 | 0.00% |
| 150 | 142.9 | 142.0 | 99% | 33 | 230 | 250 | 8495 | 0.00% |
| 200 | 190.5 | 181.2 | 95% | 70 | 290 | 400 | 10842 | 0.00% |
| 250 | 238.1 | 195.8 | 82% | 260 | 500 | 620 | 11715 | 0.00% |
| 300 | 285.7 | 195.1 | 68% | 530 | 770 | 1000 | 11675 | 0.00% |

### GET /items

| Users | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Requests | Error rate |
|---|---|---|---|---|---|---|
| 50 | 28.3 | 33 | 35 | 42 | 1701 | 0.00% |
| 100 | 57.0 | 33 | 35 | 49 | 3415 | 0.00% |
| 150 | 85.2 | 33 | 57 | 99 | 5094 | 0.00% |
| 200 | 107.8 | 62 | 220 | 300 | 6450 | 0.00% |
| 250 | 118.2 | 250 | 440 | 550 | 7070 | 0.00% |
| 300 | 118.0 | 510 | 690 | 1000 | 7057 | 0.00% |

### GET /items/[id]

| Users | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Requests | Error rate |
|---|---|---|---|---|---|---|
| 50 | 14.4 | 33 | 35 | 43 | 867 | 0.00% |
| 100 | 28.8 | 33 | 36 | 50 | 1723 | 0.00% |
| 150 | 42.8 | 33 | 58 | 110 | 2562 | 0.00% |
| 200 | 54.0 | 62 | 220 | 300 | 3231 | 0.00% |
| 250 | 57.7 | 250 | 430 | 540 | 3451 | 0.00% |
| 300 | 57.0 | 510 | 690 | 1000 | 3411 | 0.00% |

### GET /report

| Users | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Requests | Error rate |
|---|---|---|---|---|---|---|
| 50 | 5.0 | 230 | 240 | 260 | 300 | 0.00% |
| 100 | 9.1 | 230 | 240 | 250 | 546 | 0.00% |
| 150 | 14.0 | 230 | 260 | 300 | 839 | 0.00% |
| 200 | 19.4 | 260 | 430 | 510 | 1161 | 0.00% |
| 250 | 20.0 | 450 | 640 | 730 | 1194 | 0.00% |
| 300 | 20.2 | 710 | 870 | 990 | 1207 | 0.00% |

![Throughput and p95 vs users](results/chart.png)

![p95 per endpoint vs users](results/p95_by_endpoint.png)

## 6. Prediction and the gap

The prediction is in [PREDICTION.md](PREDICTION.md). It was committed before the
official run (commit `2f8b7c7`, 2026-12-06 20:47 +05:00; the first level finished at 20:49).

### 6.1 How close

| | Predicted | Measured |
|---|---|---|
| Server capacity | 200 req/s | **196 req/s** (plateau at 250 and 300 users) |
| Load from one user | 0.95 req/s | **0.954 req/s** (47.7 req/s ÷ 50 users) |
| Knee | ~210 users | **~200 users** (see section 7) |
| Error rate | 0% | 0% at every level |

Above the knee I used Little's Law: one user cycle = users ÷ throughput, and
response time = cycle − 1.0 s think time. With the **measured** throughput it works
almost exactly:

| Users | Little's Law: users ÷ throughput − 1.0 s | Measured average response time |
|---|---|---|
| 200 | 200 ÷ 181.2 − 1.0 = 104 ms | 106 ms |
| 250 | 250 ÷ 195.8 − 1.0 = 277 ms | 276 ms |
| 300 | 300 ÷ 195.1 − 1.0 = 538 ms | 531 ms |

My prediction with the theoretical 200 req/s gave 250 ms and 500 ms — about 10% too low,
only because the real capacity is 196, not 200.

### 6.2 Why capacity is 196 and not 200

At 300 users the server completes 195.1 req/s with 10 workers. So one request holds
a worker for 10 ÷ 195.1 = **51 ms on average, not 50 ms**. Where the extra ~1 ms comes from:

- `time.sleep()` wakes up a little late, never early. The fast endpoints show this:
  30 ms in code, 33 ms p50 measured (the 3 ms also include the HTTP round trip
  outside the worker pool).
- Building the JSON and writing the response happen **inside** the `with gate:` block,
  so this work also holds a worker.
- Python threads share one interpreter lock (GIL), and Locust runs on the same 4 vCPUs.
  With 300 users there are ~300 server threads plus Locust competing for CPU, so a
  thread that should continue sometimes waits for its turn.

2% lost to overhead is small. With a real database, this hidden overhead is usually much bigger.

### 6.3 Where I was wrong

1. **Queueing started earlier than I expected.** I thought response time stays near the
   base level until ~210 users. In fact `GET /items` p95 grew from 35 ms (100 users) to
   57 ms (150 users) and 220 ms (200 users) — 6× at 200 users, while throughput was still
   95% of the offered load. Reason: users do not send requests evenly. Think time is
   random, so sometimes 11 or more requests arrive in the same 30 ms and some must wait.
   The closer the workers are to 100% busy, the more often this happens. At 200 users
   the workers were ~91% busy (181.2 × 0.05 s ÷ 10 workers), and this was enough for a
   big queue.
2. **I did not think about the TCP connection queue at all.** In a short pilot run with
   Python's default backlog of 5, many requests took 1–3 s even at 100–150 users. The
   burst of new connections during ramp-up filled the queue, and the extra connections
   waited for a TCP retry (~1 s). I raised the backlog to 128. To check it on this
   machine, I repeated the 150-user level with backlog 5 (`results/extra_backlog5_150_*`):

   | GET /items, 150 users | Backlog 128 | Backlog 5 |
   |---|---|---|
   | p50 | 33 ms | 33 ms |
   | p99 | 99 ms | 110 ms |
   | p99.9 | 170 ms | 1300 ms |
   | max | 188 ms | 1505 ms |

   On this machine the effect is only in the far tail (~0.1% of requests), smaller than
   in the pilot. But it is a second hidden "WORKERS number" that the code did not show.
   It would not be visible in averages at all.

## 7. Conclusion

**The knee is at about 200 users (~180–196 req/s).** Up to 150 users the throughput
follows the offered load (99–100%) and `GET /items` p95 stays under 60 ms. At 200 users
the throughput falls behind the offered load (95%) and p95 jumps to 220 ms. From 250
users the throughput is flat at ~196 req/s, and every extra user only adds waiting time:
`GET /items` p95 is 440 ms at 250 users and 690 ms at 300 users. Errors stay at 0%,
because the server queues requests instead of rejecting them. In a real system this
queue would end in client timeouts.

If this were a real system, next I would investigate:

1. **`/report`.** It is 10% of the requests but uses about half of the worker time
   (1 × 230 ms vs 9 × 30 ms per 10 requests). Caching it or giving it a separate pool
   would roughly double the capacity for list and detail pages. Then re-run the same
   six levels and compare.
2. **The real pool limit.** Here it is a semaphore of 10. In a real app it is the DB
   connection pool or the worker count. I would find this number first, because it
   decides where the knee is.
3. **A queue timeout.** Now a request above the knee simply waits (up to ~1 s at 300 users)
   and still returns 200. A real server should stop waiting after a set time and answer
   HTTP 503, so overload shows up as errors that monitoring can see, not as slow pages.
4. **Separate load generator** and a longer soak test (30+ min at 150 users), to remove
   Locust's CPU effect and to check that the result is stable over time.

**What this test does not cover:** only read requests (no writes, no database locks),
one machine for both server and load generator, 60 s per level (no long soak test), and
Locust checks only the HTTP status code, not the content of the JSON answer.
