"""ComparisonAnalyzer — compares two AnalysisObjects dimension by dimension."""

from traceos.analytics.base import Analyzer
from traceos.core.domain import AnalysisObject, CapabilityScore


class ComparisonAnalyzer(Analyzer):
    """Cross-run comparison — returns delta per capability dimension."""

    @property
    def analyzer_id(self) -> str:
        return "comparison"

    def analyze(self, run_dir: str, eval_data: dict | None,
                events: list[dict] | None, config: dict | None) -> dict:
        # Comparison is done across two runs via engine.compare()
        # Single-run analysis returns empty
        return {}

    def compare(self, analysis1: AnalysisObject, analysis2: AnalysisObject,
                baseline_id: str = "") -> dict:
        """Compare two AnalysisObjects dimension by dimension."""
        dims = []
        all_caps = set(list(analysis1.capability.keys()) + list(analysis2.capability.keys()))

        for cap_id in sorted(all_caps):
            s1 = analysis1.capability.get(cap_id, CapabilityScore())
            s2 = analysis2.capability.get(cap_id, CapabilityScore())
            delta = s2.value - s1.value
            delta_pct = (delta / s1.value * 100) if s1.value > 0 else 0
            winner = "tie"
            if delta_pct > 5:
                winner = "current"
            elif delta_pct < -5:
                winner = "baseline"

            dims.append({
                "name": s2.label or cap_id,
                "baseline_value": round(s1.value, 3),
                "current_value": round(s2.value, 3),
                "delta": round(delta, 3),
                "delta_pct": round(delta_pct, 1),
                "winner": winner,
            })

        return {
            "baseline_run_id": baseline_id or analysis1.run_id,
            "dimensions": dims,
        }
