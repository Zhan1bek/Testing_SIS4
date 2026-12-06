# Prediction (written before the first run)

> Commit this file BEFORE you run the test. The git history then shows the
> prediction came first.

## Inputs (from target.py and locustfile.py)

- Workers: 10
- Work time: `/items` 30 ms, `/items/[id]` 30 ms, `/report` 230 ms
- Mix: 6 list : 3 detail : 1 report (out of every 10 requests)
- Think time: between 0.5 and 1.5 s, so 1.0 s on average

## 1. Server capacity

Average work time of one request — take 10 requests from the mix:
9 fast requests × 30 ms + 1 report × 230 ms = 270 + 230 = 500 ms for 10 requests,
so **50 ms per request on average**.

One worker can finish 1 / 0.05 s = 20 requests per second.
10 workers: 10 × 20 = **200 requests per second**.

## 2. Load from one virtual user

One cycle of a user = think (1.0 s) + wait for the answer (about 0.05 s) = 1.05 s.
So one user sends 1 / 1.05 = **about 0.95 requests per second**.

## 3. Users at the knee

200 req/s ÷ 0.95 req/s per user = **about 210 users**.

## What I expect at each level

| Users | Expected throughput (req/s) | Expected average response time (all requests) | Comment |
|---|---|---|---|
| 50  | ~48  | ~50 ms | far below the knee |
| 100 | ~95  | ~50 ms | below the knee |
| 150 | ~143 | ~50 ms | below the knee, but some queueing may start |
| 200 | ~190 | starts to grow | very close to the knee |
| 250 | ~200 (flat) | ~250 ms | above the knee |
| 300 | ~200 (flat) | ~500 ms | above the knee |

How I got the numbers above the knee (Little's Law, L = λ × W):
the server cannot do more than 200 req/s, so one user cycle takes
users ÷ 200 seconds. At 250 users: 250 ÷ 200 = 1.25 s per cycle,
minus 1.0 s think time = **0.25 s average response time**.
At 300 users: 300 ÷ 200 = 1.5 s, minus 1.0 s = **0.5 s**.

I also expect:

- `/report` to take ~230 ms even at low load (that is its work time).
- the **aggregated** p95 to be about 230 ms even at low load, because 10% of
  requests are reports. So I will judge the requirement on `GET /items` only.
- measured capacity a little **below** 200 req/s (my guess: 185–195), because
  real requests take a bit longer than `time.sleep()` alone.
- error rate 0%: the server queues requests, it does not reject them.
