"""Trains and saves the PyTorch SiameseSignatureNet weights (models/siamese_signature.pt).

Generates realistic synthetic handwritten cursive-name signatures (proper handwritten
names, initials, flourishes, and realistic cream-paper/shadow augmentations) across
distinct signer identities, creates genuine pairs (natural human pen jitter, slight
scale/rotation/slant) and forged pairs (different signer identities / altered strokes),
trains with CosineEmbeddingLoss, verifies held-out ROC-AUC, and saves weights.
"""

from pathlib import Path
import random
import math
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from sklearn.metrics import roc_auc_score

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.signature_similarity import SiameseSignatureNet, preprocess_signature_crop

FIRST_INITIALS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Nair", "Patel", "Deshmukh", "Iyer", "Banerjee",
    "Mehra", "Chawla", "Joshi", "Kulkarni", "Reddy", "Malhotra", "Kapoor", "Bhat",
    "Rao", "Singh", "Menon", "Das", "Bose", "Saxena", "Tiwari", "Pandey",
    "Choudhary", "Agarwal", "Khanna", "Mishra", "Chopra", "Sinha", "Bansal", "Garg",
    "Srivastava", "Yadav", "Thakur", "Sethi", "Trivedi", "Kaur", "Gill", "Bajaj",
]

SCRIPT_FONT_FAMILIES = [
    ["segoesc.ttf", "SCRIPTBL.TTF", "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"],
    ["segoepr.ttf", "ariali.ttf", "/usr/share/fonts/truetype/liberation2/LiberationSans-Italic.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"],
    ["BRUSHSCI.TTF", "FREESCPT.TTF", "segoesc.ttf", "/usr/share/fonts/truetype/liberation2/LiberationSerif-BoldItalic.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf"],
    ["georgiai.ttf", "timesi.ttf", "calibrii.ttf", "/usr/share/fonts/truetype/liberation2/LiberationSerif-Italic.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"],
    ["arial.ttf", "calibri.ttf", "/usr/share/fonts/truetype/freefont/FreeSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
]

_CACHED_FONTS: dict[tuple[int, int], ImageFont.ImageFont] = {}


def _get_script_font(size: int, family_idx: int = 0) -> ImageFont.ImageFont:
    key = (family_idx % len(SCRIPT_FONT_FAMILIES), size)
    if key in _CACHED_FONTS:
        return _CACHED_FONTS[key]
    for path in SCRIPT_FONT_FAMILIES[key[0]]:
        try:
            f = ImageFont.truetype(path, size)
            _CACHED_FONTS[key] = f
            return f
        except Exception:
            continue
    f = ImageFont.load_default()
    _CACHED_FONTS[key] = f
    return f


def _signer_display_name(signer_seed: int) -> str:
    """Maps a signer ID deterministically to a realistic signature text across diverse styles."""
    rng = np.random.default_rng(signer_seed * 131 + 7)
    init1 = FIRST_INITIALS[int(rng.integers(0, len(FIRST_INITIALS)))]
    init2 = FIRST_INITIALS[int(rng.integers(0, len(FIRST_INITIALS)))]
    last = LAST_NAMES[signer_seed % len(LAST_NAMES)]
    style = signer_seed % 5
    if style == 0:
        return f"{init1}. {last}"
    if style == 1:
        return f"{init1}.{init2}. {last}"
    if style == 2:
        return f"{last} {init1}."
    if style == 3:
        return f"{init1}. {last.upper()}"
    return f"{init1}{last.lower()[:6]}"


def render_signer_signature(
    signer_seed: int,
    variation_seed: int = 0,
    is_genuine_variation: bool = True,
) -> np.ndarray:
    """Renders realistic signatures across 5 diverse styles (cursive, initials, brush, print-hybrid, calligraphic)."""
    rng_id = np.random.default_rng(signer_seed * 997 + 13)
    rng_var = np.random.default_rng(variation_seed * 7919 + signer_seed * 31)

    h, w = 140, 340
    # Simulate clean white or slightly shaded cream cheque paper on variations
    bg_base = int(rng_var.integers(205, 255)) if variation_seed != 0 else 252
    pil_img = Image.new("L", (w, h), color=bg_base)
    draw = ImageDraw.Draw(pil_img)

    sig_name = _signer_display_name(signer_seed)
    base_font_size = int(rng_id.integers(28, 40))
    has_underline = bool(rng_id.random() > 0.30)
    has_initial_loop = bool(rng_id.random() > 0.45)
    base_slant = float(rng_id.uniform(-0.20, 0.24))

    if is_genuine_variation and variation_seed != 0:
        font_size = max(22, base_font_size + int(rng_var.integers(-2, 3)))
        dx = int(rng_var.integers(-6, 7))
        dy = int(rng_var.integers(-5, 6))
        rot_deg = float(rng_var.uniform(-5.0, 5.0))
        slant = base_slant + float(rng_var.uniform(-0.04, 0.04))
        ink_val = int(rng_var.integers(15, 78))
    else:
        font_size, dx, dy, rot_deg, slant, ink_val = base_font_size, 0, 0, 0.0, base_slant, 25

    font = _get_script_font(font_size, family_idx=signer_seed)
    tx = 28 + dx
    ty = 36 + dy

    # 80% diverse real written/script/print/monogram styles + 20% flowing calligraphic executive loops
    style_bucket = signer_seed % 5
    if style_bucket in (0, 1, 2, 3):
        draw.text((tx, ty), sig_name, fill=ink_val, font=font)
        if has_initial_loop:
            draw.arc([tx - 10, ty - 6, tx + 36, ty + 44], start=115, end=340, fill=ink_val, width=2)
    else:
        # Hybrid initial + expressive flowing calligraphic tail
        draw.text((tx, ty - 2), sig_name[:1], fill=ink_val, font=_get_script_font(font_size + 6, family_idx=2))
        num_loops = int(rng_id.integers(3, 8))
        base_amp = float(rng_id.uniform(14.0, 30.0))
        phase = float(rng_id.uniform(0.0, 2.0 * math.pi))
        span_x = float(rng_id.uniform(140.0, 220.0))
        amp_scale = float(rng_var.uniform(0.94, 1.06)) if variation_seed != 0 else 1.0
        pts_curve = []
        for i in range(80):
            t = i / 79.0
            px = tx + 24 + t * span_x + 8.0 * math.cos(t * num_loops * 2.0 * math.pi + phase)
            py = (h * 0.50) + dy + (base_amp * amp_scale) * (
                math.sin(t * num_loops * 2.0 * math.pi + phase)
                + 0.4 * math.cos(t * (num_loops + 2) * math.pi + phase)
            )
            pts_curve.append((int(np.clip(px, 6, w - 7)), int(np.clip(py, 8, h - 9))))
        draw.line(pts_curve, fill=ink_val, width=int(rng_id.integers(2, 4)))

    if has_underline:
        pts = []
        u_start = tx + 4
        u_end = min(w - 20, tx + int(len(sig_name) * font_size * 0.58))
        u_y = min(h - 16, ty + font_size + 10)
        amp = float(rng_id.uniform(-5.0, 5.0))
        for i in range(12):
            t = i / 11.0
            px = int(u_start + t * (u_end - u_start))
            py = int(u_y + amp * math.sin(t * math.pi))
            pts.append((px, py))
        draw.line(pts, fill=ink_val, width=2)

    arr = np.array(pil_img)

    # Apply subtle shear (handwriting slant) + rotation
    shear_m = np.array([[1.0, slant, -slant * (h / 2.0)], [0.0, 1.0, 0.0]], dtype=np.float32)
    arr = cv2.warpAffine(arr, shear_m, (w, h), borderValue=bg_base)
    if abs(rot_deg) > 0.1:
        rot_m = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), rot_deg, 1.0)
        arr = cv2.warpAffine(arr, rot_m, (w, h), borderValue=bg_base)

    # Slight natural camera shadow gradient + noise on variations
    if variation_seed != 0 and rng_var.random() > 0.45:
        grad = np.linspace(0, int(rng_var.integers(-25, 25)), w, dtype=np.float32)
        arr = np.clip(arr.astype(np.float32) + grad[None, :], 0, 255).astype(np.uint8)

    return preprocess_signature_crop(arr)


class SignaturePairDataset(Dataset):
    """Dataset of genuine (+1) and forged (-1) normalized handwritten signature pairs."""

    def __init__(self, signer_ids, pairs_per_signer: int = 10, seed: int = 42):
        rng = random.Random(seed)
        self.pairs = []
        signer_list = list(signer_ids)

        for sid in signer_list:
            ref_img = render_signer_signature(sid, variation_seed=0)
            for v in range(1, pairs_per_signer // 2 + 1):
                gen_img = render_signer_signature(sid, variation_seed=v, is_genuine_variation=True)
                self.pairs.append((ref_img, gen_img, 1.0))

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
        # Match signature_similarity._to_ink_tensor: 1.0 = ink stroke, 0.0 = white paper
        t1 = torch.from_numpy((255.0 - img1.astype(np.float32)) / 255.0).unsqueeze(0)
        t2 = torch.from_numpy((255.0 - img2.astype(np.float32)) / 255.0).unsqueeze(0)
        return t1, t2, torch.tensor(label, dtype=torch.float32)


def train_and_save_model(
    output_path: Path = PROJECT_ROOT / "models" / "siamese_signature.pt",
    epochs: int = 10,
    batch_size: int = 32,
) -> dict:
    torch.manual_seed(42)
    np.random.seed(42)
    random.seed(42)

    train_ds = SignaturePairDataset(range(0, 80), pairs_per_signer=10, seed=42)
    val_ds = SignaturePairDataset(range(80, 100), pairs_per_signer=10, seed=123)

    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, pin_memory=False)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, pin_memory=False)

    model = SiameseSignatureNet(embedding_dim=128)
    criterion = nn.CosineEmbeddingLoss(margin=0.50)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)
    if hasattr(optimizer, "_accelerator_graph_capture_health_check"):
        optimizer._accelerator_graph_capture_health_check = lambda: None

    print(f"Training SiameseSignatureNet on {len(train_ds)} handwritten pairs, validating on {len(val_ds)} disjoint-signer pairs...")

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
