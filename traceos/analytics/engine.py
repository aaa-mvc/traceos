"""AnalysisEngine — orchestrates all Analyzers to produce an AnalysisObject."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from traceos.analytics.base import Analyzer
from traceos.core.domain import (
    AnalysisObject,
    CapabilityScore,
    ComparisonData,
    ComparisonDimension,
    FailureTaxonomy,
    Recommendation,
    TrendData,
)


class AnalysisEngine:
    """Orchestrates Analyzer plugins to produce a unified AnalysisObject.

    Each analyzer produces a sub-dict. The engine merges them and
    wraps them in the standard AnalysisObject schema (RFC-0005).
    """

    def __init__(self, analyzers: list[Analyzer] | None = None):
        self._analyzers = analyzers or []

    def register(self, analyzer: Analyzer) -> None:
        """Register an analyzer plugin."""
        self._analyzers.append(analyzer)

    def analyze(self, run_dir: str | Path,
                run_id: str = "", experiment_id: str = "") -> AnalysisObject:
        """Run all registered analyzers and produce an AnalysisObject.

        Args:
            run_dir: Path to outputs/<run-id>/
            run_id: Run UUID.
            experiment_id: Experiment UUID.

        Returns:
            AnalysisObject with capability, failure, comparison, trend, recommendations.
        """
        run_dir = Path(run_dir)

        # Load input data
        eval_data = self._load_json(run_dir / "eval" / "summary.json")
        events = self._load_events(run_dir / "events.jsonl")
        config = self._load_json(run_dir / "experiment.json")

        # Run each analyzer and merge results
        merged: dict = {}
        for analyzer in self._analyzers:
            try:
                result = analyzer.analyze(
                    str(run_dir), eval_data, events, config
                )
                if not result:
                    continue
                aid = analyzer.analyzer_id
                if aid == "capability":
                    merged[aid] = result
                elif aid == "failure":
                    merged[aid] = FailureTaxonomy(
                        schema=result.get("schema", ""),
                        total_failures=result.get("total_failures", 0),
                        categories=result.get("categories", {}),
                        per_episode=result.get("per_episode", []),
                    )
                else:
                    merged[aid] = result
            except Exception:
                merged[analyzer.analyzer_id] = {"error": "analyzer_failed"}

        # Build standardized AnalysisObject
        return AnalysisObject(
            analysis_id=f"anl_{uuid.uuid4().hex[:12]}",
            run_id=run_id or run_dir.name,
            experiment_id=experiment_id or "",
            generated_at=datetime.now(timezone.utc).isoformat(),
            capability=merged.get("capability", {}),
            failure=merged.get("failure", FailureTaxonomy()),
            comparison=merged.get("comparison"),
            trend=merged.get("trend"),
            recommendations=merged.get("recommendations", []),
        )

    def compare(self, run_dirs: list[Path], run_ids: list[str]) -> ComparisonData:
        """Compare two runs across capability dimensions.

        Args:
            run_dirs: Paths to two output directories.
            run_ids: Corresponding run IDs.

        Returns:
            ComparisonData with dimension-by-dimension delta analysis.
        """
        if len(run_dirs) != 2:
            raise ValueError("Comparison requires exactly 2 runs")

        # Analyze both
        a1 = self.analyze(run_dirs[0], run_ids[0])
        a2 = self.analyze(run_dirs[1], run_ids[1])

        dims = []
        all_caps = set(list(a1.capability.keys()) + list(a2.capability.keys()))
        for cap_id in sorted(all_caps):
            raw1 = a1.capability.get(cap_id, {})
            raw2 = a2.capability.get(cap_id, {})
            if isinstance(raw1, dict):
                v1 = raw1.get("value", 0)
                label = raw1.get("label", cap_id)
            else:
                v1 = getattr(raw1, "value", 0)
                label = getattr(raw1, "label", cap_id)
            if isinstance(raw2, dict):
                v2 = raw2.get("value", 0)
            else:
                v2 = getattr(raw2, "value", 0)
            delta = v2 - v1
            delta_pct = (delta / v1 * 100) if v1 > 0 else 0
            winner = "tie"
            if delta_pct > 5:
                winner = "current"
            elif delta_pct < -5:
                winner = "baseline"
            dims.append(ComparisonDimension(
                name=label or cap_id,
                baseline_value=round(v1, 3),
                current_value=round(v2, 3),
                delta=round(delta, 4),
                delta_pct=round(delta_pct, 1),
                winner=winner,
            ))

        return ComparisonData(baseline_run_id=run_ids[0], dimensions=dims)

    # ── Helpers ─────────────────────────────────────────

    @staticmethod
    def _load_json(path: Path) -> dict | None:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        return None

    @staticmethod
    def _load_events(path: Path) -> list[dict] | None:
        if not path.exists():
            return None
        events = []
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    events.append(json.loads(line))
        return events
