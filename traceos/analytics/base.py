"""Analyzer ABC — unified analysis interface (RFC-0005).

All analysis is a plugin. The AnalysisEngine orchestrates analyzers.
"""

from abc import ABC, abstractmethod
from typing import Any


class Analyzer(ABC):
    """Base class for all analysis plugins.

    Each analyzer produces a sub-object that the Engine merges
    into the final AnalysisObject.
    """

    @property
    @abstractmethod
    def analyzer_id(self) -> str:
        """Unique analyzer identifier."""
        ...

    @abstractmethod
    def analyze(self, run_dir: str, eval_data: dict | None,
                events: list[dict] | None, config: dict | None) -> dict:
        """Analyze a run and return a sub-object dict.

        Args:
            run_dir: Path to outputs/<run-id>/
            eval_data: Parsed evaluation result (summary.json contents)
            events: List of event dicts from events.jsonl
            config: Experiment config dict

        Returns:
            dict to be merged into AnalysisObject under the analyzer's key.
        """
        ...

    def validate_schema(self, capability_schema: str) -> bool:
        """Can this analyzer handle the given capability schema?

        Override in domain-specific analyzers.
        """
        return True
