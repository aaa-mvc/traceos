"""Example 01: Hello TraceOS — verify installation and list commands.

Usage:
    python examples/01_hello_experiment.py
"""

import subprocess
import sys


def run(cmd: list[str]) -> None:
    print(f"\n$ {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    print(result.stdout)
    if result.returncode != 0:
        print(f"ERROR (exit {result.returncode}): {result.stderr}")
        sys.exit(result.returncode)


def main():
    print("=" * 60)
    print("TraceOS — Hello Experiment")
    print("=" * 60)

    # 1. Show version
    run([sys.executable, "-m", "traceos.cli.main", "--version"])

    # 2. Show all top-level commands
    run([sys.executable, "-m", "traceos.cli.main", "--help"])

    # 3. Show run command help
    run([sys.executable, "-m", "traceos.cli.main", "run", "--help"])

    # 4. Show datasets subcommands
    run([sys.executable, "-m", "traceos.cli.main", "datasets", "--help"])

    print("\n" + "=" * 60)
    print("TraceOS is working!")
    print("=" * 60)


if __name__ == "__main__":
    main()
