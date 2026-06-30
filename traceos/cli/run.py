"""`experiment run` — one-command experiment execution with Event emission."""

import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated, Optional

import typer

from traceos import __version__
from traceos.core.domain import Run, RunStatus
from traceos.core.errors import ConfigError
from traceos.core.events import EventStore
from traceos.core.domain import EventType
from traceos.core.spec import load_experiment_spec


def run_cmd(
    config: Annotated[
        Path,
        typer.Argument(help="Path to experiment config YAML (RFC-0001 compliant)."),
    ],
    name: Annotated[
        Optional[str],
        typer.Option("--name", help="Override experiment name."),
    ] = None,
    no_train: Annotated[
        bool,
        typer.Option("--no-train", help="Skip training (use existing checkpoint)."),
    ] = False,
    no_eval: Annotated[
        bool,
        typer.Option("--no-eval", help="Skip evaluation."),
    ] = False,
    no_report: Annotated[
        bool,
        typer.Option("--no-report", help="Skip report generation."),
    ] = False,
    no_analyze: Annotated[
        bool,
        typer.Option("--no-analyze", help="Skip analysis generation."),
    ] = False,
    output_dir: Annotated[
        Optional[Path],
        typer.Option("--output-dir", help="Override output directory."),
    ] = None,
):
    """Run a complete experiment: train + evaluate + report + analyze."""
    try:
        spec = load_experiment_spec(config)
    except ConfigError as e:
        typer.echo(f"ERROR: {e}", err=True)
        raise typer.Exit(code=3)

    if name:
        spec.name = name

    run_id = f"run_{uuid.uuid4().hex[:12]}"
    base_dir = output_dir or Path("outputs")
    run_dir = base_dir / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    run = Run(
        run_id=run_id,
        experiment_id=spec.id,
        status=RunStatus.PENDING,
        started_at=datetime.now(timezone.utc).isoformat(),
    )

    # I3: Event emission — central EventStore for this Run
    events = EventStore(run_dir)
    events.emit(EventType.EXPERIMENT_CREATED, run_id, spec.id,
                payload={"name": spec.name, "plugin": spec.dataset.plugin})

    typer.echo(f"TraceOS v{__version__}")
    typer.echo(f"Experiment: {spec.name}")
    typer.echo(f"Run: {run_id}")
    typer.echo(f"Plugin: {spec.dataset.plugin}")
    typer.echo("")

    # ── Dataset (I3: Dataset events) ─────────────────────
    typer.echo("[1/4] Preparing dataset...")
    events.emit(EventType.DATASET_DOWNLOAD_STARTED, run_id, spec.id)
    try:
        ds = _load_dataset(spec)
        ds.download(spec.dataset)
        events.emit(EventType.DATASET_DOWNLOAD_COMPLETED, run_id, spec.id)
        events.emit(EventType.DATASET_PREPARED, run_id, spec.id)
        typer.echo(f"  Dataset ready: {spec.dataset.name}")
    except Exception as e:
        events.emit(EventType.DATASET_DOWNLOAD_FAILED, run_id, spec.id,
                    payload={"error": str(e)})
        events.emit(EventType.RUN_FAILED, run_id, spec.id, payload={"stage": "dataset", "error": str(e)})
        typer.echo(f"  FAILED: {e}", err=True)
        raise typer.Exit(code=5)

    # ── Training (I3: Training events) ───────────────────
    if not no_train:
        typer.echo("[2/4] Training...")
        events.emit(EventType.TRAINING_STARTED, run_id, spec.id)
        try:
            trainer = _load_trainer(spec)
            train_dir = run_dir / "train"
            exit_code = trainer.train(spec, run, train_dir)
            if exit_code != 0:
                raise RuntimeError(f"Training exit code: {exit_code}")
            events.emit(EventType.CHECKPOINT_SAVED, run_id, spec.id,
                        payload={"path": str(train_dir / "checkpoint" / "last.pt")})
            events.emit(EventType.TRAINING_COMPLETED, run_id, spec.id)
            typer.echo("  Training completed.")
        except Exception as e:
            events.emit(EventType.TRAINING_FAILED, run_id, spec.id,
                        payload={"error": str(e)})
            events.emit(EventType.RUN_FAILED, run_id, spec.id, payload={"stage": "training", "error": str(e)})
            typer.echo(f"  FAILED: {e}", err=True)
            raise typer.Exit(code=1)

    # ── Evaluation (I3: Evaluation events) ───────────────
    if not no_eval:
        typer.echo("[3/4] Evaluating...")
        events.emit(EventType.EVALUATION_STARTED, run_id, spec.id)
        try:
            evaluator = _load_evaluator(spec)
            eval_dir = run_dir / "eval"
            result = evaluator.evaluate(run, spec.evaluation, eval_dir)
            for i, ep in enumerate(result.get("per_episode", [])):
                events.emit(EventType.EVALUATION_EPISODE_COMPLETED, run_id, spec.id,
                            payload={"episode_id": ep.get("episode_id", i),
                                     "success": ep.get("success", False)})
            events.emit(EventType.EVALUATION_COMPLETED, run_id, spec.id,
                        payload={"success_rate": result.get("success_rate", 0)})
            typer.echo(f"  Success rate: {result.get('success_rate', 0):.1%}")
        except Exception as e:
            events.emit(EventType.EVALUATION_FAILED, run_id, spec.id,
                        payload={"error": str(e)})
            events.emit(EventType.RUN_FAILED, run_id, spec.id, payload={"stage": "evaluation", "error": str(e)})
            typer.echo(f"  FAILED: {e}", err=True)
            raise typer.Exit(code=2)

    # ── Report (Sprint 4) ───────────────────────────────
    if not no_report:
        typer.echo("[4/4] Generating report...")
        from traceos.reporters.html_reporter import write_html_report
        report_path = write_html_report(run_dir)
        events.emit(EventType.REPORT_GENERATED, run_id, spec.id,
                    payload={"path": str(report_path)})
        typer.echo(f"  Report: {report_path}")
    if not no_analyze:
        typer.echo("  Analyzing...")
        from traceos.cli.analyze import _build_engine
        engine = _build_engine(spec.analysis.capability_schema)
        analysis = engine.analyze(run_dir, run_id=run_id, experiment_id=spec.id)
        import json
        from dataclasses import asdict
        analysis_path = run_dir / "analysis.json"
        analysis_path.write_text(json.dumps(asdict(analysis), indent=2, default=str), encoding="utf-8")
        events.emit(EventType.ANALYSIS_COMPLETED, run_id, spec.id,
                    payload={"path": str(analysis_path),
                             "dimensions": len(analysis.capability),
                             "recommendations": len(analysis.recommendations)})
        typer.echo(f"  AnalysisObject: {analysis_path}")

    events.emit(EventType.RUN_COMPLETED, run_id, spec.id,
                payload={"total_events": events.count()})

    # ── Register Run + write artifact index (Sprint 3) ──
    from traceos.core.registry import RunRegistry
    from traceos.artifacts.layout import snapshot_config
    from traceos.artifacts.index import write_artifact_index

    snapshot_config(spec, run_dir)
    write_artifact_index(
        run_dir, run_id, spec.id, spec.name, spec.dataset.plugin,
        success_rate=result.get("success_rate") if not no_eval else None,
        num_events=events.count(),
    )
    registry = RunRegistry(base_dir)
    registry.register(run_id, spec.id, spec.name, spec.dataset.plugin,
                      success_rate=result.get("success_rate") if not no_eval else None,
                      num_events=events.count())

    typer.echo(f"\nDone. Run: {run_id}")
    typer.echo("")
    typer.echo("What you got:")
    typer.echo(f"  report.html   --  {run_dir / 'report.html'}")
    typer.echo(f"  analysis.json --  {run_dir / 'analysis.json'}")
    typer.echo(f"  events.jsonl  --  {run_dir / 'events.jsonl'} ({events.count()} lifecycle events)")
    typer.echo("")
    typer.echo("Why this matters:")
    typer.echo("  experiment runs list              # All your experiments, searchable")
    typer.echo("  experiment compare <id1> <id2>    # Compare any two runs side by side")
    typer.echo("  experiment analyze <run-id>       # Capability scores + failure analysis + recommendations")


def _load_dataset(spec):
    plugin = spec.dataset.plugin
    if plugin == "mock":
        from traceos.plugins.mock.dataset import MockDataset
        return MockDataset()
    if plugin == "abc":
        from traceos.plugins.abc.dataset import ABCDataset
        return ABCDataset()
    if plugin == "dummy":
        import sys; sys.path.insert(0, "examples/dummy_adapter")
        from dataset import DummyDataset
        return DummyDataset()
    raise ConfigError(f"Unknown dataset plugin: {plugin}")


def _load_trainer(spec):
    plugin = spec.trainer.plugin
    if plugin == "mock":
        from traceos.plugins.mock.trainer import MockTrainer
        return MockTrainer()
    if plugin == "abc":
        from traceos.plugins.abc.trainer import ABCTrainer
        import os
        repo = os.environ.get("ABC_REPO", "G:/github/abc-robotics")
        return ABCTrainer(abc_repo=repo)
    if plugin == "dummy":
        import sys; sys.path.insert(0, "examples/dummy_adapter")
        from trainer import DummyTrainer
        return DummyTrainer()
    raise ConfigError(f"Unknown trainer plugin: {plugin}")


def _load_evaluator(spec):
    plugin = spec.evaluation.plugin
    if plugin == "mock":
        from traceos.plugins.mock.evaluator import MockEvaluator
        return MockEvaluator()
    if plugin == "abc":
        from traceos.plugins.abc.evaluator import ABCEvaluator
        import os
        repo = os.environ.get("ABC_REPO", "G:/github/abc-robotics")
        return ABCEvaluator(abc_repo=repo)
    if plugin == "dummy":
        import sys; sys.path.insert(0, "examples/dummy_adapter")
        from evaluator import DummyEvaluator
        return DummyEvaluator()
    raise ConfigError(f"Unknown evaluator plugin: {plugin}")
