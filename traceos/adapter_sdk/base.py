"""Adapter SDK base classes (ABCs) — RFC-0002.

Community contributors implement these to add new datasets, models,
trainers, evaluators, and analyzers to TraceOS. Engine code is unchanged.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class DatasetAdapter(ABC):
    """Implement to add a new dataset source (ABC, LeRobot, OpenX, etc.)."""

    @property
    @abstractmethod
    def adapter_id(self) -> str:
        """Unique adapter identifier: 'abc', 'lerobot', 'openx', etc."""
        ...

    @abstractmethod
    def download(self, spec: Any) -> Path:
        """Download and prepare dataset. Return path to prepared data."""
        ...

    @abstractmethod
    def info(self, spec: Any) -> dict[str, Any]:
        """Return dataset metadata: {name, episodes, size_gb, format, ...}."""
        ...

    @abstractmethod
    def validate(self, spec: Any) -> list[str]:
        """Validate the dataset spec. Return list of errors (empty = valid)."""
        ...


class ModelAdapter(ABC):
    """Implement to add a new model architecture."""

    @property
    @abstractmethod
    def adapter_id(self) -> str:
        """Unique adapter identifier."""
        ...

    @abstractmethod
    def validate(self, spec: Any) -> list[str]:
        """Validate the model spec. Return list of errors (empty = valid)."""
        ...


class TrainerAdapter(ABC):
    """Implement to add a new training framework.

    CRITICAL: Must NOT modify upstream algorithm code.
    Use subprocess or import public APIs only.
    """

    @property
    @abstractmethod
    def adapter_id(self) -> str:
        """Unique adapter identifier."""
        ...

    @abstractmethod
    def train(
        self,
        experiment_spec: Any,
        run: Any,
        artifacts_dir: Path,
    ) -> int:
        """Execute training. Return exit_code (0 = success).

        Args:
            experiment_spec: Full ExperimentSpec dataclass.
            run: Run dataclass with run_id and status.
            artifacts_dir: Directory for storing outputs.

        Returns:
            int: Exit code. 0 = success, non-zero = failure.
        """
        ...

    @abstractmethod
    def validate(self, spec: Any) -> list[str]:
        """Validate the trainer spec. Return list of errors (empty = valid)."""
        ...


class EvaluatorAdapter(ABC):
    """Implement to add a new evaluation method."""

    @property
    @abstractmethod
    def adapter_id(self) -> str:
        """Unique adapter identifier."""
        ...

    @abstractmethod
    def evaluate(
        self,
        run: Any,
        spec: Any,
        artifacts_dir: Path,
    ) -> dict[str, Any]:
        """Execute evaluation. Return standardized EvaluationResult as dict.

        Args:
            run: Run dataclass.
            spec: EvaluationSpec dataclass.
            artifacts_dir: Directory for storing outputs.

        Returns:
            dict: EvaluationResult fields (success_rate, num_episodes, etc.).
        """
        ...

    @abstractmethod
    def validate(self, spec: Any) -> list[str]:
        """Validate the evaluation spec. Return list of errors (empty = valid)."""
        ...


class Analyzer(ABC):
    """Implement to add a new analysis dimension.

    All analysis is a plugin. The AnalysisEngine orchestrates analyzers.
    """

    @property
    @abstractmethod
    def analyzer_id(self) -> str:
        """Unique analyzer identifier."""
        ...

    @abstractmethod
    def analyze(self, run: Any) -> dict[str, Any]:
        """Analyze a run. Return analysis sub-object as dict.

        The returned dict is merged into the final AnalysisObject.
        """
        ...

    @abstractmethod
    def validate_schema(self, capability_schema: str) -> bool:
        """Can this analyzer handle the given capability schema?

        Args:
            capability_schema: 'robotics' | 'agent' | 'ocr' | 'llm' | 'audio'.

        Returns:
            True if this analyzer supports the schema.
        """
        ...
