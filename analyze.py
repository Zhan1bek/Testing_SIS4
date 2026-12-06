"""
analyze.py - turn Locust CSV files into the results tables and a chart.

Reads  results/level_<users>_stats.csv  (written by run_all.py)
Writes results/summary.md   - tables for the report (copy them into REPORT.md)
       results/chart.png    - throughput and p95 vs users (if matplotlib is installed)

All numbers come straight from Locust's CSV. Nothing is averaged across
runs or across endpoints by this script.
"""
import csv
import re
from pathlib import Path

THINK_TIME = 1.0          # average of between(0.5, 1.5)
BASE_RESPONSE = 0.05      # expected response time at low load (weighted mix), seconds

RESULTS = Path("results")


def read_levels():
    levels = {}
    for f in RESULTS.glob("level_*_stats.csv"):
        m = re.fullmatch(r"level_(\d+)_stats\.csv", f.name)
        if not m:
            continue
        with f.open(newline="") as fh:
            rows = {row["Name"]: row for row in csv.DictReader(fh)}
        levels[int(m.group(1))] = rows
    return dict(sorted(levels.items()))


def num(row, col):
    v = row.get(col, "")
    return float(v) if v not in ("", "N/A") else float("nan")


def main():
    levels = read_levels()
    if not levels:
        raise SystemExit("No results/level_*_stats.csv found. Run run_all.py first.")

    out = []
    out.append("## All requests together (Aggregated row)\n")
    out.append("Offered load = what the users would send if the server never made them wait: "
               f"users / ({THINK_TIME} s think + {BASE_RESPONSE} s response).\n")
    out.append("| Users | Offered load (req/s) | Throughput (req/s) | Throughput / offered "
               "| p50 (ms) | p95 (ms) | p99 (ms) | Requests | Error rate |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    for users, rows in levels.items():
        a = rows["Aggregated"]
        offered = users / (THINK_TIME + BASE_RESPONSE)
        thr = num(a, "Requests/s")
        reqs = int(num(a, "Request Count"))
        fails = int(num(a, "Failure Count"))
        err = 100 * fails / reqs if reqs else 0
        out.append(f"| {users} | {offered:.1f} | {thr:.1f} | {100 * thr / offered:.0f}% "
                   f"| {num(a, '50%'):.0f} | {num(a, '95%'):.0f} | {num(a, '99%'):.0f} "
                   f"| {reqs} | {err:.2f}% |")

    endpoints = [n for n in next(iter(levels.values())) if n != "Aggregated"]
    for ep in endpoints:
        out.append(f"\n## {ep}\n")
        out.append("| Users | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Requests | Error rate |")
        out.append("|---|---|---|---|---|---|---|")
        for users, rows in levels.items():
            r = rows.get(ep)
            if not r:
                continue
            reqs = int(num(r, "Request Count"))
            fails = int(num(r, "Failure Count"))
            err = 100 * fails / reqs if reqs else 0
            out.append(f"| {users} | {num(r, 'Requests/s'):.1f} | {num(r, '50%'):.0f} "
                       f"| {num(r, '95%'):.0f} | {num(r, '99%'):.0f} | {reqs} | {err:.2f}% |")

    env = RESULTS / "environment.txt"
    if env.exists():
        out.append("\n## Environment\n\n```\n" + env.read_text().strip() + "\n```")

    (RESULTS / "summary.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))
    print("\nSaved results/summary.md")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed - skipping chart (pip install matplotlib)")
        return

    users = list(levels)
    thr = [num(levels[u]["Aggregated"], "Requests/s") for u in users]
    offered = [u / (THINK_TIME + BASE_RESPONSE) for u in users]
    fast = "GET /items" if "GET /items" in endpoints else endpoints[0]
    p95 = [num(levels[u][fast], "95%") for u in users]

    fig, ax1 = plt.subplots(figsize=(8, 4.5))
    ax1.plot(users, offered, "--", color="#999999", label="Offered load (no queue)")
    ax1.plot(users, thr, "o-", color="#1f6feb", label="Throughput (req/s)")
    ax1.set_xlabel("Concurrent users")
    ax1.set_ylabel("Requests per second")
    ax2 = ax1.twinx()
    ax2.plot(users, p95, "s-", color="#d1242f", label=f"p95 {fast} (ms)")
    ax2.set_ylabel("p95 response time (ms)")
    lines = ax1.get_legend_handles_labels()
    lines2 = ax2.get_legend_handles_labels()
    ax1.legend(lines[0] + lines2[0], lines[1] + lines2[1], loc="upper left")
    ax1.set_title("Throughput and p95 vs users")
    fig.tight_layout()
    fig.savefig(RESULTS / "chart.png", dpi=120)
    print("Saved results/chart.png")

    # p95 of every endpoint separately (never mixed into one number)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    colors = ["#1f6feb", "#8250df", "#d1242f", "#1a7f37"]
    for color, ep in zip(colors, endpoints):
        ax.plot(users, [num(levels[u][ep], "95%") for u in users], "o-",
                color=color, label=f"p95 {ep}")
    ax.set_xlabel("Concurrent users")
    ax.set_ylabel("p95 response time (ms)")
    ax.set_title("p95 per endpoint vs users")
    ax.legend(loc="upper left")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(RESULTS / "p95_by_endpoint.png", dpi=120)
    print("Saved results/p95_by_endpoint.png")


if __name__ == "__main__":
    main()
