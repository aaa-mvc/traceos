"""Example 02: Run an experiment from config.

Usage:
    python examples/02_run_with_config.py
    python examples/02_run_with_config.py --config configs/mock_bottles.yaml
"""

import subprocess
import sys
from pathlib import Path


def main():
    repo_root = Path(__file__).resolve().parents[1]
    config = repo_root / "configs" / "mock_bottles.yaml"

    if len(sys.argv) > 1:
        config = Path(sys.argv[1])

    print("=" * 60)
    print(f"TraceOS — experiment run {config}")
    print("=" * 60)

    cmd = [sys.executable, "-m", "traceos.cli.main", "run", str(config)]
    result = subprocess.run(cmd, cwd=str(repo_root))
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
