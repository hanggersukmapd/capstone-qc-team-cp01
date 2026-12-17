"""Cek apakah DINOv2 seg memang kolaps atau salah praproses.

Uji beberapa resolusi + cek logit (bukan hanya argmax).
"""
import sys
from pathlib import Path

import cv2
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from ml.dinov2_seg import DINOv2Seg  # noqa: E402

MEAN = np.array([0.485, 0.456, 0.406], np.float32)
STD = np.array([0.229, 0.224, 0.225], np.float32)
RAW = ROOT / "RAW_IMAGE_PARTS" / "PARTS"
CKPT = ROOT / "models" / "dinov2_semi_10shot_s42.pt"
p = sorted((RAW / "PART UPPR-CVR LWR-CVR" / "NG - MINUS COLLAR").glob("*.jpg"))[0]
print("img:", p.name)

model = DINOv2Seg()
model.load_state_dict(torch.load(CKPT, map_location="cpu", weights_only=False), strict=True)
model.eval()

img_orig = cv2.imread(str(p))[:, :, ::-1]
print("orig HxW:", img_orig.shape[:2])
for H, W in [(518, 518), (896, 896), (896, 504), (504, 896), (784, 784)]:
    img = cv2.resize(img_orig, (W, H))
    x = (img.astype(np.float32) / 255.0 - MEAN) / STD
    x = torch.from_numpy(np.ascontiguousarray(x.transpose(2, 0, 1)))[None]
    with torch.no_grad():
        logit = model(x)
        prob = logit.softmax(1)
        pred = logit.argmax(1)
        c = torch.bincount(pred.flatten(), minlength=4)
    tot = int(c.sum())
    # mean prob per class + max prob overall
    mp = prob.mean(dim=(0, 2, 3)).tolist()
    print(f"{H}x{W}: pred BG={int(c[0])}/{tot} "
          f"meanprob=[{', '.join(f'{v:.3f}' for v in mp)}] maxprob={float(prob.max()):.3f}")
