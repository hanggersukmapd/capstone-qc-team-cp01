"""Uji DINOv2 seg di citra asli: distribusi kelas prediksi per folder cacat.

Jalan di CPU. Bukti apakah model benar mendeteksi cacat atau (seperti UNet)
mengeluarkan Background seragam.
"""
import sys
from pathlib import Path

import cv2
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from ml.dinov2_seg import DINOv2Seg  # noqa: E402

CLASSES = ["Background", "Short_Mold", "Flash", "Minus_Collar"]
IMG_SIZE = 518
MEAN = np.array([0.485, 0.456, 0.406], np.float32)
STD = np.array([0.229, 0.224, 0.225], np.float32)
RAW = ROOT / "RAW_IMAGE_PARTS" / "PARTS"
CKPT = ROOT / "models" / "dinov2_semi_10shot_s42.pt"


def prep(path):
    img = cv2.imread(str(path))[:, :, ::-1]
    img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
    x = (img.astype(np.float32) / 255.0 - MEAN) / STD
    return np.ascontiguousarray(x.transpose(2, 0, 1))[None]


def main():
    model = DINOv2Seg()
    model.load_state_dict(torch.load(CKPT, map_location="cpu", weights_only=False), strict=True)
    model.eval()
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    print(f"{'folder':<34}{'BG%':>7}{'pred_defect%':>14}{'top_defect':>16}")
    print("-" * 72)
    for folder in sorted(RAW.rglob("*")):
        if not folder.is_dir():
            continue
        imgs = sorted(folder.glob("*.jpg"))[:n] + sorted(folder.glob("*.png"))[:n]
        if not imgs:
            continue
        with torch.no_grad():
            counts = []
            for p in imgs:
                pred = model(torch.from_numpy(prep(p))).argmax(1)[0].numpy()
                counts.append(np.bincount(pred.flatten(), minlength=4)[:4])
        c = np.sum(counts, axis=0).astype(float)
        tot = c.sum()
        bg = 100.0 * c[0] / tot
        defect = 100.0 * (tot - c[0]) / tot
        top = CLASSES[int(c[1:].argmax()) + 1] if defect > 0 else "-"
        name = folder.name + "/" + folder.parent.name[:14]
        print(f"{name:<34}{bg:>7.1f}{defect:>14.2f}{top:>16}")


if __name__ == "__main__":
    main()
