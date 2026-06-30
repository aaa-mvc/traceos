"""CapabilityAnalyzer tests — cross-domain switching."""

from traceos.analytics.capability.robotics import RoboticsCapabilityAnalyzer


def test_robotics_capability_all_dimensions():
    analyzer = RoboticsCapabilityAnalyzer()
    eval_data = {
        "success_rate": 0.85, "num_episodes": 20,
        "per_episode": [
            {"episode_id": i, "success": i < 17, "duration_s": 15 + i}
            for i in range(20)
        ],
    }
    result = analyzer.analyze("", eval_data)
    assert "cap_success" in result
    assert "cap_precision" in result
    assert "cap_speed" in result
    assert "cap_robustness" in result
    assert result["cap_success"]["value"] == 0.85


def test_robotics_capability_empty_data():
    analyzer = RoboticsCapabilityAnalyzer()
    result = analyzer.analyze("", None)
    assert result == {}


def test_capability_schema_validation():
    analyzer = RoboticsCapabilityAnalyzer()
    assert analyzer.validate_schema("robotics") is True
    assert analyzer.validate_schema("agent") is False


def test_capability_values_in_range():
    analyzer = RoboticsCapabilityAnalyzer()
    eval_data = {
        "success_rate": 0.5, "num_episodes": 10,
        "per_episode": [
            {"episode_id": i, "success": i % 2 == 0, "duration_s": 20}
            for i in range(10)
        ],
    }
    result = analyzer.analyze("", eval_data)
    for cap_id, cap in result.items():
        assert 0.0 <= cap["value"] <= 1.0, f"{cap_id} value out of range: {cap['value']}"
