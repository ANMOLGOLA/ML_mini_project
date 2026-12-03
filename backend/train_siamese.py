"""Trains and saves the PyTorch SiameseSignatureNet weights (models/siamese_signature.pt).

Generates realistic synthetic handwritten signature stroke topologies for distinct signer
identities, creates genuine pairs (natural human pen jitter, slight scale/rotation/pressure)
and forged pairs (different signer identities / altered stroke geometry), trains with
CosineEmbeddingLoss, verifies held-out ROC-AUC, and saves deterministic weights.
"""

from pathlib import Path
import random
import math
import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from sklearn.metrics import roc_auc_score

import sys
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.signature_similarity import SiameseSignatureNet, preprocess_signature_crop


def render_signer_signature(
    signer_seed: int,
    variation_seed: int = 0,
    is_genuine_variation: bool = True,
) -> np.ndarray:
    """Renders a realistic procedural cursive signature stroke for a given signer identity."""
    rng_id = np.random.default_rng(signer_seed * 997 + 13)
    rng_var = np.random.default_rng(variation_seed * 7919 + signer_seed * 31)

    h, w = 140, 320
    canvas = np.full((h, w), 255, dtype=np.uint8)

    # Signer-specific geometric parameters
    num_loops = int(rng_id.integers(3, 8))
    base_amp = float(rng_id.uniform(14.0, 34.0))
    freq_x = float(rng_id.uniform(0.035, 0.085))
    slant = float(rng_id.uniform(-0.35, 0.35))
    underline = bool(rng_id.random() > 0.45)
    start_x = float(rng_id.uniform(25.0, 55.0))
    span_x = float(rng_id.uniform(160.0, 235.0))
    phase = float(rng_id.uniform(0.0, 2 * math.pi))
    stroke_thickness = int(rng_id.integers(2, 4))

    # Natural genuine human variation (small jitter, rotation, stroke scale)
    if is_genuine_variation and variation_seed != 0:
        amp_scale = float(rng_var.uniform(0.93, 1.07))
        dx_shift = float(rng_var.uniform(-5.0, 5.0))
        dy_shift = float(rng_var.uniform(-4.0, 4.0))
        phase_jit = float(rng_var.uniform(-0.12, 0.12))
        rot_deg = float(rng_var.uniform(-4.0, 4.0))
        thickness = max(1, stroke_thickness + int(rng_var.integers(-1, 2)))
    else:
        amp_scale, dx_shift, dy_shift, phase_jit, rot_deg, thickness = 1.0, 0.0, 0.0, 0.0, 0.0, stroke_thickness

    # Build primary continuous cursive stroke
    pts = []
    steps = 90
    for i in range(steps):
        t = i / (steps - 1)
        x = start_x + t * span_x + dx_shift
        loop_term = math.sin(t * num_loops * 2.0 * math.pi + phase + phase_jit)
        harm_term = 0.45 * math.cos(t * (num_loops + 2) * math.pi + phase * 1.3)
        y = h * 0.52 + (base_amp * amp_scale) * (loop_term + harm_term) + slant * (x - w * 0.5) * 0.25 + dy_shift
        x_curved = x + 10.0 * math.cos(t * num_loops * 2.0 * math.pi + phase)
        pts.append([int(np.clip(x_curved, 5, w - 6)), int(np.clip(y, 8, h - 9))])

    pts_arr = np.array(pts, dtype=np.int32).reshape((-1, 1, 2))
    ink_val = int(rng_var.integers(15, 55)) if variation_seed != 0 else 25
    cv2.polylines(canvas, [pts_arr], isClosed=False, color=ink_val, thickness=thickness, lineType=cv2.LINE_AA)

    # Optional secondary stroke / flourish / underline
    if underline:
        u_y = int(np.clip(h * 0.78 + dy_shift, 10, h - 6))
        cv2.line(
            canvas,
            (int(start_x + 10), u_y),
            (int(min(w - 15, start_x + span_x * 0.85)), int(np.clip(u_y - rng_id.uniform(-6, 8), 10, h - 6))),
            color=ink_val,
            thickness=max(1, thickness - 1),
            lineType=cv2.LINE_AA,
        )

    # Slight rotation for genuine scan variation
    if abs(rot_deg) > 0.1:
        M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), rot_deg, 1.0)
        canvas = cv2.warpAffine(canvas, M, (w, h), borderValue=255)

    return preprocess_signature_crop(canvas)


class SignaturePairDataset(Dataset):
    """Dataset of genuine (+1) and forged (-1) normalized signature pairs."""

    def __init__(self, signer_ids, pairs_per_signer: int = 12, seed: int = 42):
        rng = random.Random(seed)
        self.pairs = []
        signer_list = list(signer_ids)

        for sid in signer_list:
            # Render reference + genuine variations for this signer
            ref_img = render_signer_signature(sid, variation_seed=0)
            for v in range(1, pairs_per_signer // 2 + 1):
                gen_img = render_signer_signature(sid, variation_seed=v, is_genuine_variation=True)
                self.pairs.append((ref_img, gen_img, 1.0))

            # Render forged pairs from distinct signer identities
            other_ids = [o for o in signer_list if o != sid]
            for f_idx in range(pairs_per_signer // 2):
                forger_id = rng.choice(other_ids)
                forged_img = render_signer_signature(forger_id, variation_seed=100 + f_idx, is_genuine_variation=True)
                self.pairs.append((ref_img, forged_img, -1.0))

        rng.shuffle(self.pairs)

    def __len__(self) -> int:
        return len(self.pairs)

    def __getitem__(self, idx: int):
        img1, img2, label = self.pairs[idx]
        t1 = torch.from_numpy(img1).float().unsqueeze(0) / 255.0
        t2 = torch.from_numpy(img2).float().unsqueeze(0) / 255.0
        return t1, t2, torch.tensor(label, dtype=torch.float32)


def train_and_save_model(
    output_path: Path = PROJECT_ROOT / "models" / "siamese_signature.pt",
    epochs: int = 12,
    batch_size: int = 32,
) -> dict:
    torch.manual_seed(42)
    np.random.seed(42)
    random.seed(42)

    # Disjoint signer identities between train (0..79) and validation (80..99) — zero leakage
    train_ds = SignaturePairDataset(range(0, 80), pairs_per_signer=10, seed=42)
    val_ds = SignaturePairDataset(range(80, 100), pairs_per_signer=10, seed=123)

    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, pin_memory=False)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, pin_memory=False)

    model = SiameseSignatureNet(embedding_dim=128)
    criterion = nn.CosineEmbeddingLoss(margin=0.35)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)
    # Prevent PyTorch 2.x Adam from probing CUDA streams on ZeroGPU CPU containers
    if hasattr(optimizer, "_accelerator_graph_capture_health_check"):
        optimizer._accelerator_graph_capture_health_check = lambda: None

    print(f"Training SiameseSignatureNet on {len(train_ds)} pairs, validating on {len(val_ds)} disjoint-signer pairs...")

    best_auc = 0.0
    best_state = None

    for epoch in range(1, epochs + 1):
        model.train()
        running_loss = 0.0
        for x1, x2, y in train_loader:
            optimizer.zero_grad()
            e1, e2 = model(x1, x2)
            loss = criterion(e1, e2, y)
            loss.backward()
            optimizer.step()
            running_loss += loss.item() * x1.size(0)

        train_loss = running_loss / len(train_ds)

        # Validation evaluation
        model.eval()
        y_true, y_scores = [], []
        gen_scores, forg_scores = [], []
        with torch.no_grad():
            for x1, x2, y in val_loader:
                e1, e2 = model(x1, x2)
                cos = F.cosine_similarity(e1, e2)
                mapped = ((cos + 1.0) / 2.0).clamp(0.0, 1.0)
                for lbl, sc in zip(y.tolist(), mapped.tolist()):
                    y_true.append(1 if lbl > 0 else 0)
                    y_scores.append(sc)
                    if lbl > 0:
                        gen_scores.append(sc)
                    else:
                        forg_scores.append(sc)

        auc = float(roc_auc_score(y_true, y_scores))
        if auc >= best_auc:
            best_auc = auc
            best_state = {k: v.cpu().clone() for k, v in model.state_dict().items()}

        print(
            f"Epoch {epoch:02d}/{epochs} | loss={train_loss:.4f} | val_auc={auc:.4f} | "
            f"mean_genuine={np.mean(gen_scores):.3f} | mean_forged={np.mean(forg_scores):.3f}",
            flush=True,
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(best_state, output_path)
    size_mb = output_path.stat().st_size / (1024 * 1024)
    print(f"Saved trained weights to {output_path} ({size_mb:.2f} MB) | Best Val ROC-AUC: {best_auc:.4f}")
    return {"val_roc_auc": round(best_auc, 4), "size_mb": round(size_mb, 2), "path": str(output_path)}


if __name__ == "__main__":
    train_and_save_model()
