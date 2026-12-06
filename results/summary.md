## All requests together (Aggregated row)

Offered load = what the users would send if the server never made them wait: users / (1.0 s think + 0.05 s response).

| Users | Offered load (req/s) | Throughput (req/s) | Throughput / offered | p50 (ms) | p95 (ms) | p99 (ms) | Requests | Error rate |
|---|---|---|---|---|---|---|---|---|
| 50 | 47.6 | 47.7 | 100% | 33 | 230 | 230 | 2868 | 0.00% |
| 100 | 95.2 | 94.9 | 100% | 33 | 230 | 230 | 5684 | 0.00% |
| 150 | 142.9 | 142.0 | 99% | 33 | 230 | 250 | 8495 | 0.00% |
| 200 | 190.5 | 181.2 | 95% | 70 | 290 | 400 | 10842 | 0.00% |
| 250 | 238.1 | 195.8 | 82% | 260 | 500 | 620 | 11715 | 0.00% |
| 300 | 285.7 | 195.1 | 68% | 530 | 770 | 1000 | 11675 | 0.00% |

## GET /items

| Users | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Requests | Error rate |
|---|---|---|---|---|---|---|
| 50 | 28.3 | 33 | 35 | 42 | 1701 | 0.00% |
| 100 | 57.0 | 33 | 35 | 49 | 3415 | 0.00% |
| 150 | 85.2 | 33 | 57 | 99 | 5094 | 0.00% |
| 200 | 107.8 | 62 | 220 | 300 | 6450 | 0.00% |
| 250 | 118.2 | 250 | 440 | 550 | 7070 | 0.00% |
| 300 | 118.0 | 510 | 690 | 1000 | 7057 | 0.00% |

## GET /items/[id]

| Users | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Requests | Error rate |
|---|---|---|---|---|---|---|
| 50 | 14.4 | 33 | 35 | 43 | 867 | 0.00% |
| 100 | 28.8 | 33 | 36 | 50 | 1723 | 0.00% |
| 150 | 42.8 | 33 | 58 | 110 | 2562 | 0.00% |
| 200 | 54.0 | 62 | 220 | 300 | 3231 | 0.00% |
| 250 | 57.7 | 250 | 430 | 540 | 3451 | 0.00% |
| 300 | 57.0 | 510 | 690 | 1000 | 3411 | 0.00% |

## GET /report

| Users | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Requests | Error rate |
|---|---|---|---|---|---|---|
| 50 | 5.0 | 230 | 240 | 260 | 300 | 0.00% |
| 100 | 9.1 | 230 | 240 | 250 | 546 | 0.00% |
| 150 | 14.0 | 230 | 260 | 300 | 839 | 0.00% |
| 200 | 19.4 | 260 | 430 | 510 | 1161 | 0.00% |
| 250 | 20.0 | 450 | 640 | 730 | 1194 | 0.00% |
| 300 | 20.2 | 710 | 870 | 990 | 1207 | 0.00% |

## Environment

```
Date: 2026-12-06T15:54:42
OS: Linux-6.8.0-149-generic-x86_64-with-glibc2.35
CPU: x86_64
CPU cores (logical): 4
Python: 3.10.12
RAM: 3.8 GB
Locust: 2.46.0
Target and load generator: same machine, 127.0.0.1
Host: Windows laptop, 11th Gen Intel(R) Core(TM) i7-11370H @ 3.30GHz
Runtime: Linux VM inside the Claude desktop app on that laptop (4 vCPU, 3.8 GB RAM visible to the VM)
Levels run one by one, target restarted before each level
```
