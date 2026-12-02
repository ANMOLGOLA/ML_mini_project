"""Tests for synthetic cheque and tamper dataset generator."""

import os
import json
from pathlib import Path
import pytest
from PIL import Image

from backend.data_generator import (
    number_to_indian_words,
    format_indian_currency,
    SyntheticChequeGenerator,
    ChequeTamperGenerator,
    build_full_dataset,
)


def test_number_to_indian_words():
    """Verify Indian legal amount in words conversion."""
    assert number_to_indian_words(50000) == "Fifty Thousand Only"
    assert number_to_indian_words(125000) == "One Lakh Twenty Five Thousand Only"
    assert number_to_indian_words(1500000) == "Fifteen Lakh Only"
    assert number_to_indian_words(0) == "Zero Only"


def test_format_indian_currency():
    """Verify Indian comma placement convention."""
    assert format_indian_currency(50000) == "50,000/-"
    assert format_indian_currency(125000) == "1,25,000/-"
    assert format_indian_currency(1500000) == "15,00,000/-"


def test_synthetic_cheque_generator_layouts():
    """Verify both Template A and Template B cheques are generated with valid metadata."""
    generator = SyntheticChequeGenerator()
    
    # Test Template A
    img_a, meta_a = generator.generate_single("TEST_001", layout_key="layout_cts2010_a", amount_numeric=25000)
    assert isinstance(img_a, Image.Image)
    assert meta_a["layout_key"] == "layout_cts2010_a"
    assert meta_a["amount_numeric"] == 25000
    assert meta_a["amount_words"] == "Twenty Five Thousand Only"
    assert meta_a["is_tampered"] is False
    
    # Test Template B
    img_b, meta_b = generator.generate_single("TEST_002", layout_key="layout_cts2010_b", amount_numeric=500000)
    assert isinstance(img_b, Image.Image)
    assert meta_b["layout_key"] == "layout_cts2010_b"
    assert meta_b["amount_numeric"] == 500000
    assert meta_b["is_tampered"] is False


def test_tamper_generator_methods():
    """Verify each tamper method sets is_tampered=True and records tamper regions."""
    generator = SyntheticChequeGenerator()
    tamperer = ChequeTamperGenerator()
    
    clean_img, clean_meta = generator.generate_single("TEST_003")
    
    # 1. Payee alteration
    t_img, t_meta = tamperer.apply_payee_alteration(clean_img, clean_meta)
    assert t_meta["is_tampered"] is True
    assert t_meta["tamper_type"] == "payee_alteration"
    assert len(t_meta["tamper_regions"]) > 0
    
    # 2. Amount alteration
    t_img, t_meta = tamperer.apply_amount_alteration(clean_img, clean_meta)
    assert t_meta["is_tampered"] is True
    assert t_meta["tamper_type"] == "amount_alteration"
    
    # 3. Copy move patch
    t_img, t_meta = tamperer.apply_copy_move_patch(clean_img, clean_meta)
    assert t_meta["is_tampered"] is True
    assert t_meta["tamper_type"] == "copy_move_patch"
    
    # 4. Blur erasure
    t_img, t_meta = tamperer.apply_blur_erasure(clean_img, clean_meta)
    assert t_meta["is_tampered"] is True
    assert t_meta["tamper_type"] == "blur_erasure"


def test_dataset_split_no_data_leakage(tmp_path):
    """Verify that all variants of a cheque remain in the exact same train/val/test split."""
    manifest = build_full_dataset(output_dir=str(tmp_path), num_clean=10, random_seed=42)
    
    # Group samples by cheque_id
    splits_per_id = {}
    for sample in manifest["samples"]:
        cid = sample["cheque_id"]
        split = sample["split"]
        if cid not in splits_per_id:
            splits_per_id[cid] = set()
        splits_per_id[cid].add(split)
        
    # Crucial assertion: each cheque_id must belong to exactly one split
    for cid, splits in splits_per_id.items():
        assert len(splits) == 1, f"Data leakage detected! Cheque {cid} appears in multiple splits: {splits}"
        
    assert manifest["summary"]["total_clean"] == 10
    assert manifest["summary"]["total_tampered"] == 20

