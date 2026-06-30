"""RecommendationAnalyzer — evidence-based suggestions for improvement."""

from traceos.analytics.base import Analyzer


class RecommendationAnalyzer(Analyzer):
    """Generates prioritized recommendations from evaluation and failure data."""

    @property
    def analyzer_id(self) -> str:
        return "recommendations"

    def analyze(self, run_dir: str, eval_data: dict | None,
                events: list[dict] | None, config: dict | None) -> dict:
        if not eval_data:
            return []

        recs = []
        success_rate = eval_data.get("success_rate", 0)
        per_episode = eval_data.get("per_episode", [])
        failures = [ep for ep in per_episode if not ep.get("success")]

        # High priority: low success rate
        if success_rate < 0.7 and failures:
            recs.append({
                "priority": "high",
                "category": "data",
                "description": f"Success rate is {success_rate:.1%}. "
                               f"{len(failures)}/{len(per_episode)} episodes failed. "
                               "Consider increasing training data or adjusting reward shaping.",
                "evidence": f"success_rate={success_rate:.3f}, failures={len(failures)}",
            })

        # Medium: timing issues
        durations = [ep.get("duration_s", 0) for ep in per_episode if ep.get("duration_s")]
        if durations and sum(durations) / len(durations) > 25:
            recs.append({
                "priority": "medium",
                "category": "architecture",
                "description": "Mean episode duration exceeds 25s. Consider reducing chunk_length "
                               "or increasing action execution speed.",
                "evidence": f"mean_duration={sum(durations)/len(durations):.1f}s",
            })

        # Low: general optimization
        if success_rate < 1.0:
            recs.append({
                "priority": "low",
                "category": "hyperparameter",
                "description": "Room for improvement. Consider hyperparameter tuning "
                               "(learning rate, batch size, architecture depth).",
                "evidence": f"current_success_rate={success_rate:.3f}",
            })

        return recs
