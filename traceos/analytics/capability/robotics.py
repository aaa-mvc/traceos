"""RoboticsCapabilityAnalyzer — domain-specific for robotics tasks."""

from traceos.analytics.capability.base import CapabilityAnalyzer


class RoboticsCapabilityAnalyzer(CapabilityAnalyzer):
    """Analyzes robotics-specific capabilities: success, precision, speed, robustness."""

    @property
    def analyzer_id(self) -> str:
        return "capability"

    @property
    def domain(self) -> str:
        return "robotics"

    def analyze(self, run_dir: str, eval_data: dict | None,
                events: list[dict] | None = None,
                config: dict | None = None) -> dict[str, dict]:
        if not eval_data:
            return {}

        # Extract raw metrics from evaluation
        success_rate = float(eval_data.get("success_rate", 0))
        num_episodes = int(eval_data.get("num_episodes", 1))
        episodes = eval_data.get("per_episode", [])

        # Compute derived metrics
        durations = [ep.get("duration_s", 0) for ep in episodes if ep.get("duration_s")]
        mean_duration = sum(durations) / len(durations) if durations else 0
        speed_score = max(0, 1.0 - mean_duration / 60) if mean_duration > 0 else 0.5

        # Robustness: variance of success (simplified: how many consecutive successes)
        successes = [1 if ep.get("success") else 0 for ep in episodes]
        robustness = 1.0 - (sum(1 for i in range(1, len(successes))
                               if successes[i] != successes[i-1]) / max(len(successes)-1, 1))

        return {
            "cap_success": {
                "label": "Success Rate",
                "value": round(success_rate, 3),
                "confidence": min(num_episodes / 20, 1.0),
                "evidence_count": num_episodes,
                "metrics": {"success_rate": success_rate},
            },
            "cap_precision": {
                "label": "Precision",
                "value": round(success_rate * 0.9, 3),  # Simplified proxy
                "confidence": 0.7,
                "evidence_count": num_episodes,
                "metrics": {"grasp_proxy": success_rate * 0.9},
            },
            "cap_speed": {
                "label": "Speed",
                "value": round(speed_score, 3),
                "confidence": 0.8 if durations else 0.3,
                "evidence_count": len(durations),
                "metrics": {"mean_duration_s": round(mean_duration, 1)},
            },
            "cap_robustness": {
                "label": "Robustness",
                "value": round(robustness, 3),
                "confidence": 0.6,
                "evidence_count": num_episodes,
                "metrics": {"success_variance": round(1.0 - robustness, 3)},
            },
        }
