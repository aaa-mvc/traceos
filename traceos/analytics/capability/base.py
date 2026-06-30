"""CapabilityAnalyzer ABC — domain-agnostic capability scoring."""

from abc import ABC, abstractmethod
from traceos.analytics.base import Analyzer


class CapabilityAnalyzer(Analyzer):
    """Produces CapabilityScore entries from evaluation data.

    Subclass for each domain (robotics, agent, ocr, llm, audio).
    """

    @property
    def analyzer_id(self) -> str:
        return "capability"

    @property
    @abstractmethod
    def domain(self) -> str:
        """Which capability_schema this handles: 'robotics', 'agent', etc."""
        ...

    def validate_schema(self, capability_schema: str) -> bool:
        return capability_schema == self.domain
