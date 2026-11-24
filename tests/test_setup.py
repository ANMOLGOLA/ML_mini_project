"""Tests for Phase 1 project scaffolding, layout configurations, and risk weights."""

import os
from pathlib import Path
import yaml
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_directory_structure_exists():
    """Verify that all core project directories exist."""
    required_dirs = [
        "config",
        "src",
        "data_synthetic",
        "models",
        "tests",
        "reports",
        "notebooks",
    ]
    for directory in required_dirs:
        dir_path = PROJECT_ROOT / directory
        assert dir_path.exists() and dir_path.is_dir(), f"Missing required directory: {directory}"


def test_requirements_file_exists_and_valid():
    """Verify requirements.txt is present and contains required libraries."""
    req_path = PROJECT_ROOT / "requirements.txt"
    assert req_path.exists()
    content = req_path.read_text(encoding="utf-8")
    expected_pkgs = ["opencv-python", "pillow", "torch", "scikit-learn", "pytest", "pyyaml"]
    for pkg in expected_pkgs:
        assert pkg in content, f"Expected package {pkg} not found in requirements.txt"


def test_layouts_config_structure():
    """Verify layouts.yaml contains valid coordinate bounds (0.0 to 1.0)."""
    layouts_file = PROJECT_ROOT / "config" / "layouts.yaml"
    assert layouts_file.exists()
    
    with open(layouts_file, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    
    assert "layouts" in data
    assert len(data["layouts"]) >= 2
    
    for layout_id, layout_info in data["layouts"].items():
        assert "name" in layout_info
        assert "regions" in layout_info
        regions = layout_info["regions"]
        required_regions = ["payee", "amount_words", "amount_numbers", "signature"]
        for region in required_regions:
            assert region in regions, f"Layout {layout_id} missing {region}"
            coords = regions[region]
            for key in ["x", "y", "w", "h"]:
                assert key in coords, f"Missing coordinate key {key} in {layout_id}:{region}"
                val = coords[key]
                assert 0.0 <= val <= 1.0, f"Coordinate {key}={val} outside [0.0, 1.0] in {layout_id}:{region}"
            assert coords["x"] + coords["w"] <= 1.01, f"Region {region} exceeds horizontal boundary"
            assert coords["y"] + coords["h"] <= 1.01, f"Region {region} exceeds vertical boundary"


def test_risk_weights_config_structure():
    """Verify risk_weights.yaml has proper threshold and weight configurations."""
    weights_file = PROJECT_ROOT / "config" / "risk_weights.yaml"
    assert weights_file.exists()
    
    with open(weights_file, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
        
    assert "risk_scoring" in data
    scoring = data["risk_scoring"]
    
    # Check thresholds
    assert "thresholds" in scoring
    thresh = scoring["thresholds"]
    assert thresh["low_risk_max"] < thresh["medium_risk_max"]
    assert thresh["medium_risk_max"] <= thresh["high_risk_min"]
    
    # Check amount validation weights
    assert "amount_validation" in scoring
    assert scoring["amount_validation"]["status_weights"]["MATCH"] == 0
    assert scoring["amount_validation"]["status_weights"]["MISMATCH"] > 0
    
    # Check signature verification config
    assert "signature_verification" in scoring
    assert 0.0 < scoring["signature_verification"]["baseline_similarity_threshold"] < 1.0

