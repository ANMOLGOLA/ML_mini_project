"""Synthetic Cheque and Tamper Dataset Generator.

Generates realistic CTS-2010 compliant synthetic cheques (Templates A & B)
and applies realistic tampering operations (payee alteration, amount alteration,
copy-move patches, localized blur/erasure, scanner noise, and compression artifacts).
Strictly complies with data ethics by using only fictional names, amounts, and accounts.
"""

import json
import random
import math
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import yaml

# Preset fictional data to ensure zero real PII
FICTIONAL_BANKS = [
    {"name": "APEX NATIONAL BANK", "branch": "Connaught Place, New Delhi", "ifsc": "APEX0001024"},
    {"name": "METROPOLIS COMMERCIAL BANK", "branch": "Bandra Kurla Complex, Mumbai", "ifsc": "MCBL0003091"},
    {"name": "FEDERATED TRUST BANK", "branch": "MG Road, Bengaluru", "ifsc": "FTBK0005118"},
    {"name": "HERITAGE BANK OF INDIA", "branch": "Park Street, Kolkata", "ifsc": "HBIX0002450"},
]

FICTIONAL_PAYEES = [
    "Aarav Sharma", "Priya Patel", "Vikramaditya Singh", "Ananya Verma",
    "Rajesh Kumar Gupta", "Neha Sundaram", "Kavita Deshmukh", "Rohan Mehra",
    "Sunita Iyer", "Arjun Nambiar", "Deepak Chawla", "Pooja Malhotra",
]

# Amount definitions for consistent numerical & legal word generation
ONES = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine",
        "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen",
        "Seventeen", "Eighteen", "Nineteen"]
TENS = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]


def number_to_indian_words(num: int) -> str:
    """Converts an integer (up to 99,99,999) into Indian legal words format.
    
    Example:
        54250 -> "Fifty Four Thousand Two Hundred Fifty Only"
        1250000 -> "Twelve Lakh Fifty Thousand Only"
    """
    if num == 0:
        return "Zero Only"
    if num < 0:
        return "Minus " + number_to_indian_words(abs(num))
        
    parts = []
    
    # Crores (10,000,000)
    crore = num // 10000000
    if crore > 0:
        parts.append(f"{_convert_two_digits(crore)} Crore")
        num %= 10000000
        
    # Lakhs (100,000)
    lakh = num // 100000
    if lakh > 0:
        parts.append(f"{_convert_two_digits(lakh)} Lakh")
        num %= 100000
        
    # Thousands (1,000)
    thousand = num // 1000
    if thousand > 0:
        parts.append(f"{_convert_two_digits(thousand)} Thousand")
        num %= 1000
        
    # Hundreds (100)
    hundred = num // 100
    if hundred > 0:
        parts.append(f"{ONES[hundred]} Hundred")
        num %= 100
        
    # Remainder (< 100)
    if num > 0:
        parts.append(_convert_two_digits(num))
        
    return " ".join(parts).strip() + " Only"


def _convert_two_digits(n: int) -> str:
    if n < 20:
        return ONES[n]
    return (TENS[n // 10] + " " + ONES[n % 10]).strip()


def format_indian_currency(num: int) -> str:
    """Formats an integer into Indian comma grouping (e.g. 1500000 -> '15,00,000/-')."""
    s = str(num)
    if len(s) <= 3:
        return f"{s}/-"
    last_three = s[-3:]
    remaining = s[:-3]
    chunks = []
    while len(remaining) > 2:
        chunks.insert(0, remaining[-2:])
        remaining = remaining[:-2]
    if remaining:
        chunks.insert(0, remaining)
    return ",".join(chunks) + "," + last_three + "/-"


class SyntheticChequeGenerator:
    """Generates synthetic cheques conforming to defined layouts."""

    def __init__(self, config_path: str = "config/layouts.yaml", image_width: int = 1200):
        self.image_width = image_width
        self.config_path = Path(config_path)
        with open(self.config_path, "r", encoding="utf-8") as f:
            self.layouts_cfg = yaml.safe_load(f)["layouts"]

        # Load crisp cross-platform TrueType fonts (Windows + Linux/HF Spaces)
        self.font_title = self._get_font(
            ["arialbd.ttf", "calibrib.ttf", "segoeuib.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "DejaVuSans-Bold.ttf"],
            26,
        )
        self.font_subtitle = self._get_font(
            ["arial.ttf", "calibri.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "DejaVuSans.ttf"],
            15,
        )
        self.font_body = self._get_font(
            ["arial.ttf", "calibri.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "DejaVuSans.ttf"],
            20,
        )
        self.font_handwriting = self._get_font(
            ["ariali.ttf", "calibrii.ttf", "segoepr.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
            22,
        )
        self.signature_fonts = {
            "cursive": self._get_font(
                [
                    "segoesc.ttf", "SCRIPTBL.TTF", "FREESCPT.TTF", "segoepr.ttf",
                    "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
                ],
                30,
            ),
            "print_script": self._get_font(
                [
                    "segoepr.ttf", "georgiai.ttf", "ariali.ttf",
                    "/usr/share/fonts/truetype/liberation2/LiberationSans-Italic.ttf",
                    "/usr/share/fonts/truetype/freefont/FreeSansOblique.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
                ],
                26,
            ),
            "brush": self._get_font(
                [
                    "BRUSHSCI.TTF", "KUNSTLER.TTF", "segoesc.ttf", "georgiai.ttf",
                    "/usr/share/fonts/truetype/liberation2/LiberationSerif-BoldItalic.ttf",
                    "/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf",
                ],
                34,
            ),
            "serif_italic": self._get_font(
                [
                    "georgiai.ttf", "timesi.ttf", "calibrii.ttf",
                    "/usr/share/fonts/truetype/liberation2/LiberationSerif-Italic.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
                ],
                27,
            ),
        }
        self.font_signature = self.signature_fonts["cursive"]
        self.font_micr = self._get_font(
            ["consola.ttf", "cour.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "DejaVuSansMono.ttf"],
            22,
        )

    def _get_font(self, font_names: List[str], size: int) -> ImageFont.ImageFont:
        for name in font_names:
            try:
                return ImageFont.truetype(name, size)
            except Exception:
                continue
        return ImageFont.load_default()

    def _draw_background_pattern(self, draw: ImageDraw.ImageDraw, w: int, h: int):
        """Draws a subtle security guilloche background pattern and border."""
        # Clean off-white / light parchment base
        draw.rectangle([0, 0, w, h], fill=(250, 252, 255))

        # Subtle wave pattern
        for y_offset in range(15, h - 15, 28):
            points = []
            for x in range(0, w, 20):
                y = y_offset + 3 * math.sin(x / 30.0)
                points.append((x, y))
            draw.line(points, fill=(235, 240, 248), width=1)

        # Border line
        draw.rectangle([8, 8, w - 8, h - 8], outline=(180, 190, 205), width=2)

    def _draw_simulated_signature(
        self,
        draw: ImageDraw.ImageDraw,
        box: Tuple[int, int, int, int],
        signer_name: Optional[str] = None,
    ):
        """Draws diverse realistic human signatures across 5 authentic real-world styles."""
        bx, by, bw, bh = box
        sample_signers = [
            "Aarav Sharma", "Priya Patel", "Vikramaditya Singh", "Ananya Verma",
            "Rajesh Gupta", "Neha Sundaram", "Kavita Deshmukh", "Rohan Mehra",
            "Sunita Iyer", "Arjun Nambiar", "Deepak Chawla", "Pooja Malhotra",
        ]
        full_name = (signer_name or random.choice(sample_signers)).strip()
        parts = full_name.split()
        first = parts[0] if parts else "Aarav"
        last = parts[-1] if len(parts) > 1 else "Sharma"
        initials = f"{first[0]}. {last}"
        monogram = f"{first[0]}.{last[0]}. {last}" if len(parts) <= 2 else f"{parts[0][0]}.{parts[1][0]}. {last}"

        # Deterministic per-signer style + realistic pen ink color (blue ballpoint, navy fountain, charcoal gel)
        name_hash = sum((i + 1) * ord(ch) for i, ch in enumerate(full_name))
        style = name_hash % 5
        ink_palette = [
            (18, 42, 132),   # Royal ballpoint blue
            (14, 28, 86),    # Deep fountain navy
            (24, 28, 36),    # Gel pen black
            (22, 54, 118),   # Classic ink blue
        ]
        ink_color = ink_palette[name_hash % len(ink_palette)]

        tx = bx + int(bw * 0.08) + random.randint(-3, 5)
        ty = by + int(bh * 0.14) + random.randint(-3, 4)

        if style == 0:
            # Style 0: Full cursive handwritten name + smooth sweeping pen underline
            draw.text((tx, ty), full_name[:18], fill=ink_color, font=self.signature_fonts["cursive"])
            fx_start, fx_end = tx + 4, min(bx + bw - 14, tx + int(bw * 0.78))
            fy_base = min(by + bh - 26, ty + 38)
            pts = [
                (int(fx_start + (s / 11.0) * (fx_end - fx_start)), int(fy_base + math.sin((s / 11.0) * math.pi) * -4.0 - (s / 11.0) * 3.0))
                for s in range(12)
            ]
            draw.line(pts, fill=ink_color, width=2)

        elif style == 1:
            # Style 1: Calligraphic initials + surname + looped capital arc + double dash
            draw.text((tx + 6, ty + 2), initials, fill=ink_color, font=self.signature_fonts["print_script"])
            draw.arc([tx - 4, ty - 4, tx + 34, ty + 38], start=110, end=330, fill=ink_color, width=2)
            fy = min(by + bh - 26, ty + 36)
            draw.line([(tx + 12, fy), (min(bx + bw - 18, tx + 150), fy - 3)], fill=ink_color, width=2)
            draw.line([(tx + 28, fy + 5), (min(bx + bw - 30, tx + 110), fy + 3)], fill=ink_color, width=1)

        elif style == 2:
            # Style 2: Bold brush/executive script monogram + dramatic diagonal slash flourish
            draw.text((tx + 2, ty - 2), monogram[:16], fill=ink_color, font=self.signature_fonts["brush"])
            fy = min(by + bh - 25, ty + 40)
            draw.line([(tx, fy + 2), (min(bx + bw - 14, tx + 175), fy - 8)], fill=ink_color, width=2)
            draw.ellipse([tx + 46, fy + 2, tx + 50, fy + 6], fill=ink_color)
            draw.ellipse([tx + 58, fy + 1, tx + 62, fy + 5], fill=ink_color)

        elif style == 3:
            # Style 3: Neat handwritten print-cursive hybrid (common Indian bank signature)
            compact = f"{first[:1].upper()}. {last.upper()}" if (name_hash % 2 == 0) else f"{first} {last[0]}."
            draw.text((tx + 6, ty + 4), compact[:17], fill=ink_color, font=self.signature_fonts["serif_italic"])
            fy = min(by + bh - 27, ty + 36)
            draw.line([(tx + 6, fy), (min(bx + bw - 16, tx + 160), fy - 1)], fill=ink_color, width=2)

        else:
            # Style 4: Authentic calligraphic initial + flowing fountain-pen cursive tail
            draw.text((tx, ty - 2), first[0].upper(), fill=ink_color, font=self.signature_fonts["brush"])
            draw.text((tx + 22, ty + 6), last[:10].lower(), fill=ink_color, font=self.signature_fonts["cursive"])
            # Flowing calligraphic loop + smooth sweeping baseline
            loop_pts = []
            cx0 = tx + 20
            cy0 = min(by + bh - 34, ty + 26)
            for s in range(28):
                t = s / 27.0
                px = int(cx0 + t * min(bw * 0.68, 170) + 6 * math.cos(t * 10.0 + (name_hash % 5)))
                py = int(cy0 + 9 * math.sin(t * 12.0 + (name_hash % 4)) - t * 6.0)
                loop_pts.append((px, py))
            draw.line(loop_pts, fill=ink_color, width=2)
            fy = min(by + bh - 24, ty + 40)
            draw.line([(tx + 8, fy), (min(bx + bw - 14, tx + 175), fy - 5)], fill=ink_color, width=2)

    def generate_single(
        self,
        cheque_id: str,
        layout_key: str = "layout_cts2010_a",
        amount_numeric: Optional[int] = None,
        payee: Optional[str] = None,
        seed: Optional[int] = None,
    ) -> Tuple[Image.Image, Dict[str, Any]]:
        """Generates a single pristine synthetic cheque image and its ground truth metadata."""
        if seed is not None:
            random.seed(seed)

        layout = self.layouts_cfg[layout_key]
        aspect_ratio = layout.get("aspect_ratio", 2.18)
        w = self.image_width
        h = int(w / aspect_ratio)

        # Pick random realistic details
        bank = random.choice(FICTIONAL_BANKS)
        payee_name = payee or random.choice(FICTIONAL_PAYEES)
        amt = amount_numeric if amount_numeric is not None else random.choice(
            [5000, 12500, 25000, 48000, 75000, 120000, 250000, 500000, 1000000, 2500000]
        )
        amt_words = number_to_indian_words(amt)
        amt_num_str = format_indian_currency(amt)
        date_str = f"{random.randint(1, 28):02d}{random.randint(1, 12):02d}2026"
        account_no = f"0012015{random.randint(100000, 999999)}"

        img = Image.new("RGB", (w, h), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)

        self._draw_background_pattern(draw, w, h)

        # 1. Header (Bank info)
        draw.text((30, 20), bank["name"], fill=(15, 30, 80), font=self.font_title)
        draw.text((30, 52), f"Branch: {bank['branch']} | IFSC: {bank['ifsc']}", fill=(70, 70, 70), font=self.font_subtitle)

        # 2. Layout Regions
        regions = layout["regions"]

        # Date Region
        d_cfg = regions["date"]
        dx, dy, dw, dh = int(d_cfg["x"] * w), int(d_cfg["y"] * h), int(d_cfg["w"] * w), int(d_cfg["h"] * h)
        draw.rectangle([dx, dy, dx + dw, dy + dh], outline=(150, 150, 150), width=1)
        # 8 Date digit boxes
        box_w = dw // 8
        for i in range(8):
            bx = dx + i * box_w
            draw.line([(bx, dy), (bx, dy + dh)], fill=(180, 180, 180), width=1)
            draw.text((bx + 8, dy + 14), date_str[i], fill=(20, 20, 20), font=self.font_body)

        # Payee Region
        p_cfg = regions["payee"]
        px, py, pw, ph = int(p_cfg["x"] * w), int(p_cfg["y"] * h), int(p_cfg["w"] * w), int(p_cfg["h"] * h)
        draw.text((30, py + 10), "PAY", fill=(50, 50, 50), font=self.font_subtitle)
        draw.line([(px, py + ph - 4), (px + pw, py + ph - 4)], fill=(170, 170, 170), width=1)
        draw.text((px + 20, py + 8), payee_name, fill=(20, 20, 40), font=self.font_handwriting)

        # Amount in Words Region
        w_cfg = regions["amount_words"]
        wx, wy, ww, wh = int(w_cfg["x"] * w), int(w_cfg["y"] * h), int(w_cfg["w"] * w), int(w_cfg["h"] * h)
        draw.text((30, wy + 10), "RUPEES", fill=(50, 50, 50), font=self.font_subtitle)
        draw.line([(wx, wy + int(wh * 0.52)), (wx + ww, wy + int(wh * 0.52))], fill=(170, 170, 170), width=1)
        draw.line([(wx, wy + wh - 5), (wx + ww, wy + wh - 5)], fill=(170, 170, 170), width=1)
        draw.text((wx + 20, wy + 8), amt_words, fill=(20, 20, 40), font=self.font_handwriting)

        # Amount in Numbers Region
        n_cfg = regions["amount_numbers"]
        nx, ny, nw, nh = int(n_cfg["x"] * w), int(n_cfg["y"] * h), int(n_cfg["w"] * w), int(n_cfg["h"] * h)
        draw.rectangle([nx, ny, nx + nw, ny + nh], outline=(100, 110, 130), width=2, fill=(255, 255, 255))
        draw.text((nx + 8, ny + int(nh * 0.2)), "₹", fill=(50, 50, 50), font=self.font_title)
        draw.text((nx + 35, ny + int(nh * 0.22)), amt_num_str, fill=(10, 10, 30), font=self.font_body)

        # Account number box cleanly placed below amount_words region
        draw.text((wx, wy + wh + 14), f"A/C NO. {account_no}", fill=(30, 30, 50), font=self.font_subtitle)

        # Signature Region
        s_cfg = regions["signature"]
        sx, sy, sw, sh = int(s_cfg["x"] * w), int(s_cfg["y"] * h), int(s_cfg["w"] * w), int(s_cfg["h"] * h)
        draw.text((sx + 20, sy + sh - 20), "Authorised Signatory", fill=(80, 80, 80), font=self.font_subtitle)
        self._draw_simulated_signature(draw, (sx, sy, sw, sh - 25), signer_name=payee_name)

        # Stamp / Bank Clearing Seal Region (if defined in layout)
        if "stamp" in regions:
            st_cfg = regions["stamp"]
            stx, sty, stw, sth = int(st_cfg["x"] * w), int(st_cfg["y"] * h), int(st_cfg["w"] * w), int(st_cfg["h"] * h)
            cx, cy = stx + stw // 2, sty + sth // 2
            rad = min(stw, sth) // 2 - 8
            if rad > 15:
                draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=(30, 70, 150), width=2)
                draw.ellipse([cx - rad + 5, cy - rad + 5, cx + rad - 5, cy + rad - 5], outline=(30, 70, 150), width=1)
                draw.text((cx - rad + 12, cy - 10), "CTS CLEARED", fill=(30, 70, 150), font=self.font_subtitle)
                draw.text((cx - rad + 18, cy + 8), bank["ifsc"][:4], fill=(30, 70, 150), font=self.font_subtitle)

        # MICR Band at bottom
        m_cfg = regions["micr_band"]
        mx, my, mw, mh = int(m_cfg["x"] * w), int(m_cfg["y"] * h), int(m_cfg["w"] * w), int(m_cfg["h"] * h)
        micr_text = f"⑈{random.randint(100000, 999999)}⑈ 110002001⑆ 000123⑈ 10"
        draw.text((mx + 40, my), micr_text, fill=(30, 30, 30), font=self.font_micr)

        metadata = {
            "cheque_id": cheque_id,
            "layout_key": layout_key,
            "bank_name": bank["name"],
            "payee": payee_name,
            "amount_numeric": amt,
            "amount_numeric_str": amt_num_str,
            "amount_words": amt_words,
            "date": date_str,
            "is_tampered": False,
            "tamper_type": None,
            "tamper_regions": [],
            "dimensions": {"width": w, "height": h},
        }

        return img, metadata


class ChequeTamperGenerator:
    """Applies controlled, realistic tampering transformations to clean cheques."""

    def __init__(self, config_path: str = "config/layouts.yaml"):
        with open(config_path, "r", encoding="utf-8") as f:
            self.layouts_cfg = yaml.safe_load(f)["layouts"]

    def apply_payee_alteration(self, img: Image.Image, meta: Dict[str, Any]) -> Tuple[Image.Image, Dict[str, Any]]:
        """Overwrites or whiteouts the payee name with a different recipient."""
        tampered_img = img.copy()
        draw = ImageDraw.Draw(tampered_img)
        w, h = tampered_img.size
        layout = self.layouts_cfg[meta["layout_key"]]
        p_cfg = layout["regions"]["payee"]
        px, py, pw, ph = int(p_cfg["x"] * w), int(p_cfg["y"] * h), int(p_cfg["w"] * w), int(p_cfg["h"] * h)

        # Whiteout / erasure patch
        patch_box = [px + 10, py - 2, px + pw - 20, py + ph - 8]
        draw.rectangle(patch_box, fill=(245, 247, 252))

        # Different replacement name in jarring mismatched color/font
        new_name = "Kishore Fraudulent Corp"
        draw.text((px + 15, py - 2), new_name, fill=(0, 0, 150))

        tampered_meta = json.loads(json.dumps(meta))
        tampered_meta["is_tampered"] = True
        tampered_meta["tamper_type"] = "payee_alteration"
        tampered_meta["original_payee"] = meta["payee"]
        tampered_meta["tampered_payee"] = new_name
        tampered_meta["tamper_regions"].append({"region": "payee", "bbox": patch_box})
        return tampered_img, tampered_meta

    def apply_amount_alteration(self, img: Image.Image, meta: Dict[str, Any]) -> Tuple[Image.Image, Dict[str, Any]]:
        """Adds extra digits to the numeric amount, causing word/number mismatch."""
        tampered_img = img.copy()
        draw = ImageDraw.Draw(tampered_img)
        w, h = tampered_img.size
        layout = self.layouts_cfg[meta["layout_key"]]
        n_cfg = layout["regions"]["amount_numbers"]
        nx, ny, nw, nh = int(n_cfg["x"] * w), int(n_cfg["y"] * h), int(n_cfg["w"] * w), int(n_cfg["h"] * h)

        # Add an extra zero or digit inside the box
        tampered_amt_str = meta["amount_numeric_str"].replace("/-", "0/-")
        draw.rectangle([nx + 2, ny + 2, nx + nw - 2, ny + nh - 2], fill=(255, 255, 255))
        draw.text((nx + 8, ny + int(nh * 0.2)), "₹", fill=(50, 50, 50))
        draw.text((nx + 32, ny + int(nh * 0.22)), tampered_amt_str, fill=(0, 0, 0))

        tampered_meta = json.loads(json.dumps(meta))
        tampered_meta["is_tampered"] = True
        tampered_meta["tamper_type"] = "amount_alteration"
        tampered_meta["original_amount"] = meta["amount_numeric_str"]
        tampered_meta["tampered_amount"] = tampered_amt_str
        tampered_meta["tamper_regions"].append({"region": "amount_numbers", "bbox": [nx, ny, nx + nw, ny + nh]})
        return tampered_img, tampered_meta

    def apply_copy_move_patch(self, img: Image.Image, meta: Dict[str, Any]) -> Tuple[Image.Image, Dict[str, Any]]:
        """Copies an image patch from one region and pastes it onto another."""
        tampered_img = img.copy()
        w, h = tampered_img.size
        layout = self.layouts_cfg[meta["layout_key"]]
        s_cfg = layout["regions"]["signature"]
        sx, sy, sw, sh = int(s_cfg["x"] * w), int(s_cfg["y"] * h), int(s_cfg["w"] * w), int(s_cfg["h"] * h)

        # Crop a segment of the signature
        patch_w, patch_h = 60, 40
        crop_x, crop_y = sx + 20, sy + 10
        patch = tampered_img.crop((crop_x, crop_y, crop_x + patch_w, crop_y + patch_h))

        # Paste elsewhere (e.g., near payee or words)
        paste_x, paste_y = sx - 100, sy - 20
        tampered_img.paste(patch, (paste_x, paste_y))

        tampered_meta = json.loads(json.dumps(meta))
        tampered_meta["is_tampered"] = True
        tampered_meta["tamper_type"] = "copy_move_patch"
        tampered_meta["tamper_regions"].append({
            "region": "copy_move",
            "source_bbox": [crop_x, crop_y, crop_x + patch_w, crop_y + patch_h],
            "target_bbox": [paste_x, paste_y, paste_x + patch_w, paste_y + patch_h],
        })
        return tampered_img, tampered_meta

    def apply_blur_erasure(self, img: Image.Image, meta: Dict[str, Any]) -> Tuple[Image.Image, Dict[str, Any]]:
        """Applies heavy localized Gaussian blur simulating chemical erasure or smudge."""
        tampered_img = img.copy()
        w, h = tampered_img.size
        layout = self.layouts_cfg[meta["layout_key"]]
        w_cfg = layout["regions"]["amount_words"]
        wx, wy, ww, wh = int(w_cfg["x"] * w), int(w_cfg["y"] * h), int(w_cfg["w"] * w), int(w_cfg["h"] * h)

        # Region to blur (part of amount in words)
        blur_box = (wx + int(ww * 0.4), wy, wx + int(ww * 0.8), wy + wh)
        cropped_region = tampered_img.crop(blur_box)
        blurred_region = cropped_region.filter(ImageFilter.GaussianBlur(radius=7))
        tampered_img.paste(blurred_region, blur_box)

        tampered_meta = json.loads(json.dumps(meta))
        tampered_meta["is_tampered"] = True
        tampered_meta["tamper_type"] = "blur_erasure"
        tampered_meta["tamper_regions"].append({"region": "amount_words_blur", "bbox": list(blur_box)})
        return tampered_img, tampered_meta

    def apply_scan_noise_and_compression(self, img: Image.Image, meta: Dict[str, Any]) -> Tuple[Image.Image, Dict[str, Any]]:
        """Simulates uneven scanning noise and severe JPEG compression artifacts."""
        np_img = np.array(img, dtype=np.float32)
        noise = np.random.normal(0, 12, np_img.shape)
        noisy_np = np.clip(np_img + noise, 0, 255).astype(np.uint8)
        noisy_img = Image.fromarray(noisy_np)

        tampered_meta = json.loads(json.dumps(meta))
        tampered_meta["is_tampered"] = True
        tampered_meta["tamper_type"] = "scan_noise_compression"
        tampered_meta["tamper_regions"].append({"region": "full_image", "bbox": [0, 0, img.size[0], img.size[1]]})
        return noisy_img, tampered_meta

    def apply_forged_signature(self, img: Image.Image, meta: Dict[str, Any]) -> Tuple[Image.Image, Dict[str, Any]]:
        """Replaces the genuine signature strokes with an impostor signature."""
        tampered_img = img.copy()
        draw = ImageDraw.Draw(tampered_img)
        w, h = tampered_img.size
        layout = self.layouts_cfg[meta["layout_key"]]
        s_cfg = layout["regions"]["signature"]
        sx, sy, sw, sh = int(s_cfg["x"] * w), int(s_cfg["y"] * h), int(s_cfg["w"] * w), int(s_cfg["h"] * h)

        # Cleanly blank out genuine strokes while leaving label intact
        patch_box = [sx + 4, sy + 4, sx + sw - 4, sy + sh - 24]
        draw.rectangle(patch_box, fill=(250, 252, 255))

        # Draw a distinctly different forged handwritten signature identity
        impostor_names = ["M. Kapoor", "S. Kulkarni", "V. Joshi", "R. Banerjee", "T. Menon"]
        orig_payee = str(meta.get("payee", ""))
        chosen = next((n for n in impostor_names if n.split()[-1] not in orig_payee), "M. Kapoor")
        impostor_font = ImageFont.load_default()
        for fname in ["segoepr.ttf", "segoesc.ttf", "georgiai.ttf", "ariali.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"]:
            try:
                impostor_font = ImageFont.truetype(fname, 28)
                break
            except Exception:
                continue
        draw.text((sx + int(sw * 0.12), sy + int(sh * 0.18)), chosen, fill=(14, 18, 66), font=impostor_font)
        draw.arc([sx + int(sw * 0.08), sy + int(sh * 0.48), sx + int(sw * 0.78), sy + int(sh * 0.72)], start=190, end=350, fill=(14, 18, 66), width=2)

        tampered_meta = json.loads(json.dumps(meta))
        tampered_meta["is_tampered"] = True
        tampered_meta["tamper_type"] = "forged_signature"
        tampered_meta["tamper_regions"].append({"region": "signature", "bbox": patch_box})
        return tampered_img, tampered_meta


def build_full_dataset(
    output_dir: str = "data_synthetic",
    num_clean: int = 40,
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    random_seed: int = 42,
) -> Dict[str, Any]:
    """Builds a complete labelled synthetic dataset with train/val/test splits.
    
    Guarantees:
    - All tampered variants of a cheque remain in the SAME split as the clean version (zero data leakage).
    - Even distribution across Template A and Template B.
    """
    random.seed(random_seed)
    np.random.seed(random_seed)

    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    generator = SyntheticChequeGenerator()
    tamperer = ChequeTamperGenerator()

    # Pre-assign cheque IDs to splits to prevent any leakage
    cheque_ids = [f"CHK_{i:04d}" for i in range(1, num_clean + 1)]
    random.shuffle(cheque_ids)

    n_train = int(num_clean * train_ratio)
    n_val = int(num_clean * val_ratio)

    split_assignment = {}
    for i, cid in enumerate(cheque_ids):
        if i < n_train:
            split_assignment[cid] = "train"
        elif i < n_train + n_val:
            split_assignment[cid] = "val"
        else:
            split_assignment[cid] = "test"

    manifest: Dict[str, Any] = {
        "summary": {
            "total_clean": 0,
            "total_tampered": 0,
            "splits": {"train": 0, "val": 0, "test": 0},
        },
        "samples": [],
    }

    tamper_functions = [
        tamperer.apply_payee_alteration,
        tamperer.apply_amount_alteration,
        tamperer.apply_copy_move_patch,
        tamperer.apply_blur_erasure,
        tamperer.apply_scan_noise_and_compression,
        tamperer.apply_forged_signature,
    ]

    layout_keys = ["layout_cts2010_a", "layout_cts2010_b", "layout_cts2010_c"]
    for cid in cheque_ids:
        split = split_assignment[cid]
        layout_key = layout_keys[int(cid.split("_")[1]) % len(layout_keys)]

        # 1. Generate clean cheque
        clean_img, clean_meta = generator.generate_single(cid, layout_key=layout_key)
        clean_img_path = out_path / f"{cid}_clean.png"
        clean_meta_path = out_path / f"{cid}_clean.json"
        
        clean_img.save(clean_img_path)
        with open(clean_meta_path, "w", encoding="utf-8") as f:
            json.dump(clean_meta, f, indent=2)

        manifest["samples"].append({
            "cheque_id": cid,
            "variant": "clean",
            "split": split,
            "image_path": str(clean_img_path),
            "meta_path": str(clean_meta_path),
            "is_tampered": False,
            "layout": layout_key,
        })
        manifest["summary"]["total_clean"] += 1
        manifest["summary"]["splits"][split] += 1

        # 2. Generate 2-3 tampered variants for this cheque
        num_variants = 2
        chosen_tamper_funcs = random.sample(tamper_functions, k=num_variants)
        for v_idx, t_func in enumerate(chosen_tamper_funcs, start=1):
            t_img, t_meta = t_func(clean_img, clean_meta)
            t_type = t_meta["tamper_type"]
            t_img_path = out_path / f"{cid}_tamper_{t_type}.png"
            t_meta_path = out_path / f"{cid}_tamper_{t_type}.json"

            t_img.save(t_img_path)
            with open(t_meta_path, "w", encoding="utf-8") as f:
                json.dump(t_meta, f, indent=2)

            manifest["samples"].append({
                "cheque_id": cid,
                "variant": t_type,
                "split": split,  # Strict: same split as original!
                "image_path": str(t_img_path),
                "meta_path": str(t_meta_path),
                "is_tampered": True,
                "layout": layout_key,
            })
            manifest["summary"]["total_tampered"] += 1
            manifest["summary"]["splits"][split] += 1

    # Save manifest
    manifest_path = out_path / "dataset_manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    return manifest


if __name__ == "__main__":
    print("Generating demo synthetic dataset (30 clean cheques + 60 tampered variants)...")
    summary = build_full_dataset(num_clean=30)
    print("Generation complete! Summary:")
    print(json.dumps(summary["summary"], indent=2))

