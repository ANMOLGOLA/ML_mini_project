"""Offline CPU Model Training & Export Script.

Trains and exports all 3 local neural models required by the CTS-2010 Audit Engine:
1. models/cts_fields_detector.onnx  - 7-field normalized bounding-box regressor
2. models/siamese_signature.pt      - Contrastive Siamese CNN for signature biometrics
3. models/tamper_patch_cnn.pt       - TamperPatchCNN for Grad-CAM & structural tamper scoring
"""

import random
import sys
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, TensorDataset

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.data_generator import ChequeTamperGenerator, SyntheticChequeGenerator
from backend.field_detector import FIELD_ORDER
from backend.signature_similarity import SiameseSignatureNet, preprocess_signature_crop
from backend.image_forensics import TamperPatchCNN

MODELS_DIR = PROJECT_ROOT / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)


class FieldDetectorNet(nn.Module):
    """Compact multi-box regressor mapping (3, 160, 320) -> (7 * 4) normalized boxes."""

    def __init__(self, num_fields: int = 7):
        super().__init__()
        self.backbone = nn.Sequential(
            nn.Conv2d(3, 16, 3, stride=2, padding=1),
            nn.ReLU(inplace=True),
            nn.Conv2d(16, 32, 3, stride=2, padding=1),
            nn.ReLU(inplace=True),
            nn.Conv2d(32, 64, 3, stride=2, padding=1),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((4, 8)),
        )
        self.head = nn.Sequential(
            nn.Flatten(),
            nn.Linear(64 * 4 * 8, 128),
            nn.ReLU(inplace=True),
            nn.Linear(128, num_fields * 4),
            nn.Sigmoid(),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.head(self.backbone(x))


def train_and_export_field_detector():
    print("[1/3] Training 7-field CTS-2010 detector & exporting ONNX...")
    gen = SyntheticChequeGenerator()
    layouts = ["layout_cts2010_a", "layout_cts2010_b", "layout_cts2010_c"]

    xs, ys = [], []
    for i in range(90):
        lk = layouts[i % len(layouts)]
        pil_img, _ = gen.generate_single(f"DET_{i:03d}", layout_key=lk, seed=1000 + i)
        bgr = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
        resized = cv2.resize(bgr, (320, 160), interpolation=cv2.INTER_AREA)
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
        xs.append(np.transpose(rgb, (2, 0, 1)))

        reg = gen.layouts_cfg[lk]["regions"]
        boxes = []
        for fn in FIELD_ORDER:
            r = reg[fn]
            boxes.extend([r["x"], r["y"], r["w"], r["h"]])
        ys.append(boxes)

    X = torch.tensor(np.array(xs), dtype=torch.float32)
    Y = torch.tensor(np.array(ys), dtype=torch.float32)
    loader = DataLoader(TensorDataset(X, Y), batch_size=16, shuffle=True)

    model = FieldDetectorNet(num_fields=len(FIELD_ORDER))
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    loss_fn = nn.SmoothL1Loss()

    model.train()
    for epoch in range(25):
        for bx, by in loader:
            opt.zero_grad()
            pred = model(bx)
            loss = loss_fn(pred, by)
            loss.backward()
            opt.step()

    model.eval()
    dummy = torch.randn(1, 3, 160, 320)
    onnx_path = MODELS_DIR / "cts_fields_detector.onnx"
    torch.onnx.export(
        model,
        dummy,
        str(onnx_path),
        input_names=["image"],
        output_names=["boxes"],
        opset_version=17,
        dynamo=False,
    )
    print(f"  Exported {onnx_path} ({onnx_path.stat().st_size // 1024} KB)")


def _draw_random_sig(seed: int, jitter: int = 0) -> np.ndarray:
    rng = random.Random(seed)
    canvas = np.full((120, 260), 255, dtype=np.uint8)
    n_pts = rng.randint(5, 8)
    pts = []
    cx = 25
    for _ in range(n_pts):
        cx = min(240, cx + rng.randint(20, 42))
        cy = rng.randint(20, 95)
        pts.append([cx, cy])
    pts_arr = np.array(pts, dtype=np.int32)
    if jitter > 0:
        jrng = np.random.RandomState(seed + jitter)
        pts_arr = pts_arr + jrng.randint(-4, 5, size=pts_arr.shape)
    cv2.polylines(canvas, [pts_arr], False, 15, thickness=2)
    # Underline or flourish
    if rng.random() > 0.4:
        cv2.line(canvas, (20, 95 + (jitter % 3)), (200, 92 - (jitter % 3)), 20, 2)
    else:
        cv2.ellipse(canvas, (130, 60), (45, 18), 0, 0, 360, 20, 2)
    return preprocess_signature_crop(canvas)


def train_siamese_signature():
    print("[2/3] Training SiameseSignatureNet on genuine vs forged pairs...")
    torch.manual_seed(42)
    net = SiameseSignatureNet(embedding_dim=128)
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)

    x1_list, x2_list, labels = [], [], []
    for base_id in range(40):
        g1 = _draw_random_sig(base_id, jitter=0)
        g2 = _draw_random_sig(base_id, jitter=base_id + 1)
        f1 = _draw_random_sig(base_id + 500, jitter=0)

        t_g1 = (255.0 - g1.astype(np.float32)) / 255.0
        t_g2 = (255.0 - g2.astype(np.float32)) / 255.0
        t_f1 = (255.0 - f1.astype(np.float32)) / 255.0

        # Genuine pair (label +1)
        x1_list.append(t_g1[None, ...])
        x2_list.append(t_g2[None, ...])
        labels.append(1.0)
        # Forged pair (label -1)
        x1_list.append(t_g1[None, ...])
        x2_list.append(t_f1[None, ...])
        labels.append(-1.0)

    X1 = torch.tensor(np.array(x1_list), dtype=torch.float32)
    X2 = torch.tensor(np.array(x2_list), dtype=torch.float32)
    Y = torch.tensor(np.array(labels), dtype=torch.float32)

    loader = DataLoader(TensorDataset(X1, X2, Y), batch_size=16, shuffle=True)
    loss_fn = nn.CosineEmbeddingLoss(margin=0.35)

    net.train()
    for epoch in range(12):
        for b1, b2, by in loader:
            opt.zero_grad()
            e1, e2 = net(b1, b2)
            loss = loss_fn(e1, e2, by)
            loss.backward()
            opt.step()
        print(f"  Siamese epoch {epoch+1}/12 done", flush=True)

    net.eval()
    pt_path = MODELS_DIR / "siamese_signature.pt"
    torch.save(net.state_dict(), pt_path)
    print(f"  Saved {pt_path} ({pt_path.stat().st_size // 1024} KB)")


def train_tamper_patch_cnn():
    print("[3/3] Training TamperPatchCNN for Grad-CAM forensics...")
    torch.manual_seed(42)
    gen = SyntheticChequeGenerator()
    tamp = ChequeTamperGenerator()

    xs, ys = [], []
    for i in range(24):
        lk = "layout_cts2010_a" if i % 2 == 0 else "layout_cts2010_b"
        c_pil, c_meta = gen.generate_single(f"CNN_{i:03d}", layout_key=lk, seed=2000 + i)
        c_bgr = cv2.cvtColor(np.array(c_pil), cv2.COLOR_RGB2BGR)
        c_res = cv2.resize(c_bgr, (256, 128), interpolation=cv2.INTER_AREA)
        xs.append(np.transpose(cv2.cvtColor(c_res, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0, (2, 0, 1)))
        ys.append(0.0)

        t_fn = [
            tamp.apply_payee_alteration,
            tamp.apply_amount_alteration,
            tamp.apply_copy_move_patch,
            tamp.apply_blur_erasure,
        ][i % 4]
        t_pil, _ = t_fn(c_pil, c_meta)
        t_bgr = cv2.cvtColor(np.array(t_pil), cv2.COLOR_RGB2BGR)
        t_res = cv2.resize(t_bgr, (256, 128), interpolation=cv2.INTER_AREA)
        xs.append(np.transpose(cv2.cvtColor(t_res, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0, (2, 0, 1)))
        ys.append(1.0)

    X = torch.tensor(np.array(xs), dtype=torch.float32)
    Y = torch.tensor(np.array(ys), dtype=torch.float32)
    loader = DataLoader(TensorDataset(X, Y), batch_size=16, shuffle=True)

    model = TamperPatchCNN()
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    loss_fn = nn.BCEWithLogitsLoss()

    model.train()
    for epoch in range(12):
        for bx, by in loader:
            opt.zero_grad()
            logits = model(bx)
            loss = loss_fn(logits, by)
            loss.backward()
            opt.step()
        print(f"  PatchCNN epoch {epoch+1}/12 done", flush=True)

    model.eval()
    pt_path = MODELS_DIR / "tamper_patch_cnn.pt"
    torch.save(model.state_dict(), pt_path)
    print(f"  Saved {pt_path} ({pt_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    train_and_export_field_detector()
    train_siamese_signature()
    train_tamper_patch_cnn()
    print("All local models trained and exported successfully.")
