"""TrendAnalyzer — detects metric trends across runs."""

from traceos.analytics.base import Analyzer


class TrendAnalyzer(Analyzer):
    """Tracks success_rate trends across multiple runs of the same experiment.

    Single-run: returns single data point.
    Multi-run: returns series for trend detection.
    """

    @property
    def analyzer_id(self) -> str:
        return "trend"

    def analyze(self, run_dir: str, eval_data: dict | None,
                events: list[dict] | None, config: dict | None) -> dict:
        if not eval_data:
            return {"runs": [], "series": {}}

        return {
            "runs": [eval_data.get("run_id", "")],
            "series": {
                "success_rate": [eval_data.get("success_rate", 0)],
            },
        }
