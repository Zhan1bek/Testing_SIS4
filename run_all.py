"""
run_all.py - run the load test at several load levels, one after another.

Before running: start the target in another terminal:
    python3 target.py

Then:
    python3 run_all.py                      # default levels, 60 s each
    python3 run_all.py --levels 50 100 150  # your own levels
    python3 run_all.py --duration 30        # shorter runs for a quick check

For every level it writes results/level_<users>_stats.csv (and history),
then saves the machine info to results/environment.txt.
After it finishes, run:  python3 analyze.py
"""
import argparse
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HOST = "http://127.0.0.1:8000"
RAMP_SECONDS = 5          # all users start within ~5 s, then stats are reset
PAUSE_BETWEEN = 10        # let the server calm down between levels


def server_is_up():
    try:
        with urllib.request.urlopen(HOST + "/items", timeout=2) as r:
            return r.status == 200
    except Exception:
        return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--levels", type=int, nargs="+",
                        default=[50, 100, 150, 200, 250, 300])
    parser.add_argument("--duration", type=int, default=60,
                        help="seconds measured at each level (after ramp-up)")
    args = parser.parse_args()

    if not server_is_up():
        sys.exit(f"Target is not running on {HOST}. Start it first: python3 target.py")

    Path("results").mkdir(exist_ok=True)
    subprocess.run([sys.executable, "env_info.py"], check=False)

    for i, users in enumerate(args.levels):
        spawn_rate = max(1, users // RAMP_SECONDS)
        run_time = args.duration + RAMP_SECONDS
        print(f"\n=== Level {users} users: spawn rate {spawn_rate}/s, "
              f"run time {run_time}s (first {RAMP_SECONDS}s is ramp-up, not measured) ===")
        cmd = [
            sys.executable, "-m", "locust",
            "-f", "locustfile.py",
            "--host", HOST,
            "--headless",
            "--users", str(users),
            "--spawn-rate", str(spawn_rate),
            "--run-time", f"{run_time}s",
            "--reset-stats",            # drop the ramp-up period from the numbers
            "--csv", f"results/level_{users}",
            "--only-summary",
            "--loglevel", "WARNING",
        ]
        subprocess.run(cmd, check=False)
        if i < len(args.levels) - 1:
            time.sleep(PAUSE_BETWEEN)

    print("\nDone. Now run:  python3 analyze.py")


if __name__ == "__main__":
    main()
