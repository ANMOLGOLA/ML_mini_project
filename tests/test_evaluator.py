"""Unit Tests for Evaluator Benchmarking and Metric Artifacts."""

from pathlib import Path
import json
import pytest

from backend.evaluator import ModelEvaluator


def test_evaluator_execution_and_metrics_schema(tmp_path):
    """Verify that ModelEvaluator executes across test samples and generates complete metrics."""
    evaluator = ModelEvaluator()
    evaluator.reports_dir = tmp_path
    # Evaluate a quick slice (e.g. 6 samples) isolated to tmp_path
    metrics = evaluator.evaluate_test_split(max_samples=6)

    # Required top-level keys
    required_keys = {
        "field_extraction",
        "amount_validation_accuracy",
        "signature_verification",
        "tamper_detection",
        "latency_seconds",
        "failure_case_analysis",
    }
    assert required_keys.issubset(set(metrics.keys()))

    # Verify field extraction metrics
    assert "payee_extraction_acc" in metrics["field_extraction"]
    assert "amount_numbers_acc" in metrics["field_extraction"]

    # Verify failure cases
    assert len(metrics["failure_case_analysis"]) >= 3
    for fc in metrics["failure_case_analysis"]:
        assert "case_id" in fc
        assert "observed_behavior" in fc
        assert "engine_mitigation" in fc

    # Verify generated plots and json
    assert (tmp_path / "evaluation_metrics.json").exists()
    assert (tmp_path / "confusion_matrix_tamper.png").exists()
    assert (tmp_path / "runtime_latency_histogram.png").exists()
    assert (tmp_path / "per_module_accuracy_bar.png").exists()
