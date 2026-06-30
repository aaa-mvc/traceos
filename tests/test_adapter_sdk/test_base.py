"""Test Adapter SDK ABC interface definitions."""

from traceos.adapter_sdk.base import (
    DatasetAdapter,
    ModelAdapter,
    TrainerAdapter,
    EvaluatorAdapter,
    Analyzer,
)


def test_dataset_adapter_is_abc():
    """DatasetAdapter cannot be instantiated directly."""
    try:
        DatasetAdapter()  # type: ignore
        assert False, "Should have raised TypeError"
    except TypeError:
        pass  # Expected: can't instantiate abstract class


def test_trainer_adapter_is_abc():
    """TrainerAdapter cannot be instantiated directly."""
    try:
        TrainerAdapter()  # type: ignore
        assert False, "Should have raised TypeError"
    except TypeError:
        pass


def test_evaluator_adapter_is_abc():
    """EvaluatorAdapter cannot be instantiated directly."""
    try:
        EvaluatorAdapter()  # type: ignore
        assert False, "Should have raised TypeError"
    except TypeError:
        pass


def test_analyzer_is_abc():
    """Analyzer cannot be instantiated directly."""
    try:
        Analyzer()  # type: ignore
        assert False, "Should have raised TypeError"
    except TypeError:
        pass


def test_model_adapter_is_abc():
    """ModelAdapter cannot be instantiated directly."""
    try:
        ModelAdapter()  # type: ignore
        assert False, "Should have raised TypeError"
    except TypeError:
        pass
