"""FailureAnalyzer tests."""

from traceos.analytics.failure.robotics import RoboticsFailureAnalyzer


def test_failure_classification():
    analyzer = RoboticsFailureAnalyzer()
    eval_data = {
        "per_episode": [
            {"episode_id": 0, "success": True, "duration_s": 15},
            {"episode_id": 1, "success": False, "duration_s": 3.0},   # grasp_failure
            {"episode_id": 2, "success": False, "duration_s": 30.0},  # timeout
            {"episode_id": 3, "success": False, "duration_s": 12.0},  # placement_miss
        ],
    }
    result = analyzer.analyze("", eval_data)
    assert result["total_failures"] == 3
    assert result["categories"].get("grasp_failure", 0) == 1
    assert result["categories"].get("timeout", 0) == 1
    assert result["categories"].get("placement_miss", 0) == 1


def test_failure_all_success():
    analyzer = RoboticsFailureAnalyzer()
    eval_data = {
        "per_episode": [
            {"episode_id": i, "success": True, "duration_s": 15}
            for i in range(5)
        ],
    }
    result = analyzer.analyze("", eval_data)
    assert result["total_failures"] == 0
    assert result["categories"] == {}


def test_failure_empty_data():
    analyzer = RoboticsFailureAnalyzer()
    result = analyzer.analyze("", None)
    assert result["total_failures"] == 0
