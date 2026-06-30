"""RecommendationAnalyzer tests."""

from traceos.analytics.recommendation.base import RecommendationAnalyzer


def test_recommendation_low_success():
    analyzer = RecommendationAnalyzer()
    eval_data = {
        "success_rate": 0.55, "num_episodes": 20,
        "per_episode": [
            {"episode_id": i, "success": i < 11, "duration_s": 15}
            for i in range(20)
        ],
    }
    result = analyzer.analyze("", eval_data, None, None)
    assert len(result) >= 2  # high priority + low priority
    assert result[0]["priority"] == "high"


def test_recommendation_high_success():
    analyzer = RecommendationAnalyzer()
    eval_data = {
        "success_rate": 0.95, "num_episodes": 20,
        "per_episode": [
            {"episode_id": i, "success": True, "duration_s": 15}
            for i in range(20)
        ],
    }
    result = analyzer.analyze("", eval_data, None, None)
    assert len(result) == 1  # only low priority
    assert result[0]["priority"] == "low"
