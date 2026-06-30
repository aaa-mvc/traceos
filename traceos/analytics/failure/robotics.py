"""RoboticsFailureAnalyzer — robotics-specific failure classification."""

from traceos.analytics.failure.base import FailureAnalyzer


class RoboticsFailureAnalyzer(FailureAnalyzer):
    """Classifies robotics failures: grasp, placement, collision, timeout."""

    @property
    def analyzer_id(self) -> str:
        return "failure"

    def analyze(self, run_dir: str, eval_data: dict | None,
                events: list[dict] | None = None, config: dict | None = None) -> dict:
        if not eval_data:
            return {"schema": "robotics_default", "total_failures": 0,
                    "categories": {}, "per_episode": []}

        episodes = eval_data.get("per_episode", [])
        categories: dict[str, int] = {}
        per_episode = []

        for ep in episodes:
            if ep.get("success"):
                per_episode.append({"episode_id": ep.get("episode_id", 0),
                                    "failure_type": None, "description": "success"})
                continue

            # Simplified failure classification based on available data
            # In production, this would use trajectory analysis
            duration = ep.get("duration_s", 0)
            if duration > 25:
                ftype = "timeout"
            elif duration < 5:
                ftype = "grasp_failure"
            else:
                ftype = "placement_miss"

            categories[ftype] = categories.get(ftype, 0) + 1
            per_episode.append({
                "episode_id": ep.get("episode_id", 0),
                "failure_type": ftype,
                "description": f"Episode failed: {ftype} (duration: {duration:.1f}s)",
            })

        return {
            "schema": "robotics_default",
            "total_failures": sum(categories.values()),
            "categories": categories,
            "per_episode": per_episode,
        }
