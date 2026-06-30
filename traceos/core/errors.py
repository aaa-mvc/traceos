"""Unified error types for TraceOS."""


class TraceOSError(Exception):
    """Base error for all TraceOS exceptions."""
    exit_code: int = 20

    def __init__(self, message: str = ""):
        super().__init__(message)
        self.message = message


class ConfigError(TraceOSError):
    """Configuration is invalid."""
    exit_code = 3


class PluginError(TraceOSError):
    """Plugin not found or invalid."""
    exit_code = 11


class AdapterError(TraceOSError):
    """Adapter validation or execution failed."""
    exit_code = 12


class RunNotFoundError(TraceOSError):
    """Run ID not found in registry."""
    exit_code = 10


class TrainingError(TraceOSError):
    """Training failed."""
    exit_code = 1


class EvaluationError(TraceOSError):
    """Evaluation failed."""
    exit_code = 2


class AnalysisError(TraceOSError):
    """Analysis failed."""
    exit_code = 4


class DatasetError(TraceOSError):
    """Dataset download or preparation failed."""
    exit_code = 5
