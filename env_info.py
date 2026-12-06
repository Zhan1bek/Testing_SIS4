"""
env_info.py - record the machine the test ran on (results/environment.txt).
A result without its conditions has no meaning, so this runs before every test.
"""
import datetime
import os
import platform
from pathlib import Path

lines = [
    f"Date: {datetime.datetime.now().isoformat(timespec='seconds')}",
    f"OS: {platform.platform()}",
    f"CPU: {platform.processor() or platform.machine()}",
    f"CPU cores (logical): {os.cpu_count()}",
    f"Python: {platform.python_version()}",
]
try:
    import psutil  # installed together with locust
    lines.append(f"RAM: {psutil.virtual_memory().total / 1024**3:.1f} GB")
except ImportError:
    lines.append("RAM: unknown (psutil not installed)")
try:
    import locust
    lines.append(f"Locust: {locust.__version__}")
except ImportError:
    lines.append("Locust: not installed")
lines.append("Target and load generator: same machine, 127.0.0.1")

Path("results").mkdir(exist_ok=True)
Path("results/environment.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
