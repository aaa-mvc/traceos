"""FailureAnalyzer ABC — classifies failure modes from episode data."""

from traceos.analytics.base import Analyzer


class FailureAnalyzer(Analyzer):
    """Classifies failures into taxonomy categories."""

    @property
    def analyzer_id(self) -> str:
        return "failure"
