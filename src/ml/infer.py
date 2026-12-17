"""Adapter inference DINOv2 seg -> payload `/api/detect` (boxes + verdict).

Satu modul, jalan CPU, model dimuat sekali (lazy singleton).

PERINGATAN (lihat docs/audit_dinov2_semi_10shot.md): checkpoint
`dinov2_semi_10shot_s42.pt` yang ada di `models/` sekarang DEGENERATE —
memprediksi Background seragam, jadi adapter ini akan selalu mengembalikan
`boxes=[]` -> ACCEPT. Kode di sini benar dan akan langsung berfungsi begitu
Rifan mengirim checkpoint yang terlatih (arsitektur sama, `strict=True`).

Kelas model: 0 Background, 1 Short_Mold, 2 Flash, 3 Minus_Collar
(belum ada silver_streak / filter_media_over -> kelas itu tak bisa keluar).
"""
from __future__ import annotations

import functools
from pathlib import Path
from typing import Optional

import numpy as np

# Nama model (indeks kelas) -> nama taxonomy kontrak (docs/defect_taxonomy.md).
# Index 0 = Background, tidak dipetakan.
MODEL_CLASS_MAP = {
    1: "short_shot",
    2: "flash",
    3: "minus_collar",
}

IMG_SIZE = 518
IMG_MEAN = np.array([0.485, 0.456, 0.406], np.float32)
IMG_STD = np.array([0.229, 0.224, 0.225], np.float32)
MIN_AREA_PCT = 0.05  # abaikan pecahan piksel nyasar; ponytail: tune saat checkpoint sehat

ROOT = Path(__file__).resolve().parents[2]
CKPT = ROOT / "models" / "dinov2_semi_10shot_s42.pt"


@functools.lru_cache(maxsize=1)
def _model():
    import torch
    from ml.dinov2_seg import DINOv2Seg

    if not CKPT.exists():
        raise FileNotFoundError(f"Checkpoint tidak ada: {CKPT}")
    m = DINOv2Seg()
    m.load_state_dict(torch.load(CKPT, map_location="cpu", weights_only=False), strict=True)
    m.eval()
    return m


def _preprocess(img_bgr: np.ndarray) -> "np.ndarray":
    import cv2

    img = cv2.resize(img_bgr[:, :, ::-1], (IMG_SIZE, IMG_SIZE))
    x = (img.astype(np.float32) / 255.0 - IMG_MEAN) / IMG_STD
    return np.ascontiguousarray(x.transpose(2, 0, 1))[None]


def predict_mask(img_bgr: np.ndarray) -> np.ndarray:
    """Kembalikan label map (H,W) pada resolusi IMG_SIZE, nilai = indeks kelas."""
    import torch

    model = _model()
    with torch.no_grad():
        logit = model(torch.from_numpy(_preprocess(img_bgr)))
    return logit.argmax(1)[0].numpy().astype(np.uint8)


def mask_to_boxes(mask: np.ndarray, prob: Optional[np.ndarray] = None) -> list[dict]:
    """Label map -> [{class_name, confidence, area_pct, bbox:[x,y,w,h] relatif 0..1}].

    Satu box per komponen kelas cacat (8-connectivity). Bounding box relatif
    ke ukuran gambar supaya UI bisa gambar langsung.
    """
    import cv2

    h, w = mask.shape
    boxes: list[dict] = []
    for cls_id, class_name in MODEL_CLASS_MAP.items():
        m = (mask == cls_id).astype(np.uint8)
        if not m.any():
            continue
        n, labels, stats, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
        for i in range(1, n):  # 0 = background komponen
            x, y, bw, bh, area = stats[i]
            area_pct = 100.0 * area / (h * w)
            if area_pct < MIN_AREA_PCT:
                continue
            conf = float(prob[cls_id][labels == i].mean()) if prob is not None else 1.0
            boxes.append({
                "class_name": class_name,
                "confidence": round(conf, 4),
                "area_pct": round(area_pct, 4),
                "bbox": [round(x / w, 4), round(y / h, 4),
                         round(bw / w, 4), round(bh / h, 4)],
            })
    return boxes


def detect_image(img_bgr: np.ndarray) -> dict:
    """Entry point untuk `/api/detect`. Tidak menyentuh `decide()` (pemanggil)."""
    import torch

    model = _model()
    with torch.no_grad():
        logit = model(torch.from_numpy(_preprocess(img_bgr)))
        prob = logit.softmax(1)[0].numpy()
        mask = logit.argmax(1)[0].numpy().astype(np.uint8)
    return {"boxes": mask_to_boxes(mask, prob), "mask_shape": list(mask.shape)}


if __name__ == "__main__":
    # self-check: citra sintetis tidak boleh crash & bentuk payload konsisten.
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

    img = np.zeros((518, 518, 3), np.uint8)
    out = detect_image(img)
    assert isinstance(out["boxes"], list), out
    for b in out["boxes"]:
        assert set(b) == {"class_name", "confidence", "area_pct", "bbox"}
        assert b["class_name"] in MODEL_CLASS_MAP.values()
        assert len(b["bbox"]) == 4
    print("infer self-check OK:", len(out["boxes"]), "box, mask", out["mask_shape"])
    sys.exit(0)
