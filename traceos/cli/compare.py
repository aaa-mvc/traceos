"""`experiment compare` — cross-experiment comparison."""

import json
from pathlib import Path
from typing import Annotated, Optional

import typer

from traceos.analytics.engine import AnalysisEngine
from traceos.analytics.capability.robotics import RoboticsCapabilityAnalyzer
from traceos.analytics.failure.robotics import RoboticsFailureAnalyzer
from traceos.analytics.compare.base import ComparisonAnalyzer
from dataclasses import asdict


def compare_cmd(
    run_id_1: Annotated[str, typer.Argument(help="First run ID (baseline).")],
    run_id_2: Annotated[str, typer.Argument(help="Second run ID (comparison).")],
    dimensions: Annotated[Optional[list[str]], typer.Option("--dimensions", help="Dimensions to compare.")] = None,
    output: Annotated[Optional[Path], typer.Option("--output", help="Custom output path.")] = None,
):
    """Compare two experiment runs across capability dimensions."""
    base = Path("outputs")
    dir1, dir2 = base / run_id_1, base / run_id_2
    for d, rid in [(dir1, run_id_1), (dir2, run_id_2)]:
        if not d.exists():
            typer.echo(f"Run not found: {rid}", err=True)
            raise typer.Exit(code=10)

    engine = AnalysisEngine()
    engine.register(RoboticsCapabilityAnalyzer())
    engine.register(RoboticsFailureAnalyzer())

    comparison = engine.compare([dir1, dir2], [run_id_1, run_id_2])

    result = asdict(comparison)
    if dimensions:
        result["dimensions"] = [d for d in result["dimensions"]
                                if d["name"] in dimensions]

    dest = output or (base / f"comparison_{run_id_1[:8]}_vs_{run_id_2[:8]}.json")
    dest.write_text(json.dumps(result, indent=2), encoding="utf-8")

    typer.echo(f"Comparison: {dest}")
    for d in result["dimensions"]:
        delta_str = f"+{d['delta_pct']}%" if d['delta_pct'] > 0 else f"{d['delta_pct']}%"
        typer.echo(f"  {d['name']:<20} {d['baseline_value']:.3f} -> {d['current_value']:.3f} "
                   f"({delta_str}) [{d['winner']}]")
