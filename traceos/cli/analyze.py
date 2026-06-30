"""`experiment analyze` — generate AnalysisObject."""

import json
from pathlib import Path
from typing import Annotated, Optional

import typer

from traceos.analytics.engine import AnalysisEngine
from traceos.analytics.capability.robotics import RoboticsCapabilityAnalyzer
from traceos.analytics.failure.robotics import RoboticsFailureAnalyzer
from traceos.analytics.compare.base import ComparisonAnalyzer
from traceos.analytics.trend.base import TrendAnalyzer
from traceos.analytics.recommendation.base import RecommendationAnalyzer
from dataclasses import asdict


def _build_engine(schema: str = "robotics") -> AnalysisEngine:
    engine = AnalysisEngine()
    if schema == "robotics":
        engine.register(RoboticsCapabilityAnalyzer())
        engine.register(RoboticsFailureAnalyzer())
    # Other schemas (agent, ocr, llm, audio) — plug in different analyzers
    engine.register(ComparisonAnalyzer())
    engine.register(TrendAnalyzer())
    engine.register(RecommendationAnalyzer())
    return engine


def analyze_cmd(
    run_id: Annotated[str, typer.Argument(help="Run ID to analyze.")],
    schema: Annotated[Optional[str], typer.Option("--schema", help="Capability schema: robotics | agent.")] = None,
    baseline: Annotated[Optional[str], typer.Option("--baseline", help="Comparison baseline run-id.")] = None,
    output: Annotated[Optional[Path], typer.Option("--output", help="Custom output path.")] = None,
):
    """Analyze a run — generate AnalysisObject with capability/failure/recommendations."""
    run_dir = Path("outputs") / run_id
    if not run_dir.exists():
        typer.echo(f"Run not found: {run_id}", err=True)
        raise typer.Exit(code=10)

    engine = _build_engine(schema or "robotics")
    analysis = engine.analyze(run_dir, run_id=run_id)

    # Serialize AnalysisObject to JSON (RFC-0005: output is structured JSON, not PNG/HTML)
    result = _serialize(analysis)
    dest = output or (run_dir / "analysis.json")
    dest.write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")

    typer.echo(f"AnalysisObject: {dest}")
    typer.echo(f"  Capability dimensions: {len(analysis.capability)}")
    typer.echo(f"  Failures: {analysis.failure.total_failures if hasattr(analysis.failure, 'total_failures') else 0}")
    typer.echo(f"  Recommendations: {len(analysis.recommendations)}")


def _serialize(analysis) -> dict:
    """Convert AnalysisObject to JSON-serializable dict."""
    from dataclasses import asdict
    result = asdict(analysis)
    # Clean up empty comparison/trend
    for key in ("comparison", "trend"):
        if result.get(key) is None:
            result[key] = {}
    return result
