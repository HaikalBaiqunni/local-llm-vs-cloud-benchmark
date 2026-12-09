"""Score each model's task1-3 solutions. Usage: py score.py [results_dir]"""
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
RESULTS = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "results"
TASKS = ["task1", "task2", "task3"]


def run(model_dir: Path, task: str) -> str:
    if not (model_dir / f"{task}.py").exists():
        return "missing"
    env = dict(os.environ, PYTHONPATH=str(model_dir), PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "--tb=no", "-p", "no:cacheprovider",
         str(HERE / "tests" / f"test_{task}.py")],
        capture_output=True, text=True, env=env, cwd=model_dir, timeout=120,
    )
    out = p.stdout
    passed = sum(int(x) for x in re.findall(r"(\d+) passed", out))
    failed = sum(int(x) for x in re.findall(r"(\d+) failed", out))
    if "error" in out.lower() and passed + failed == 0:
        return "ERROR"
    return f"{passed}/{passed + failed}"


models = sorted(d for d in RESULTS.iterdir() if d.is_dir()) if RESULTS.exists() else []
if not models:
    sys.exit(f"No model folders in {RESULTS}")
print(f"{'model':<14}" + "".join(f"{t:>10}" for t in TASKS))
for m in models:
    print(f"{m.name:<14}" + "".join(f"{run(m, t):>10}" for t in TASKS))
