"""Uji sintetis DINOv2 seg: apakah model bereaksi ke sinyal apa pun?

Kalau semua input -> BG hampir seragam, checkpoint kolaps (sama seperti UNet).
"""
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from ml.dinov2_seg import DINOv2Seg  # noqa: E402

CKPT = ROOT / "models" / "dinov2_semi_10shot_s42.pt"
model = DINOv2Seg()
model.load_state_dict(torch.load(CKPT, map_location="cpu", weights_only=False), strict=True)
model.eval()


def probe(name, x):
    with torch.no_grad():
        logit = model(x)
    prob = logit.softmax(1)
    pred = logit.argmax(1)
    c = torch.bincount(pred.flatten(), minlength=4).tolist()
    per = [float(prob[:, i].max()) for i in range(4)]
    print(f"{name:<16} pred={c} logit[min,max]=[{float(logit.min()):.2f},{float(logit.max()):.2f}] "
          f"maxprob_per_class=[{', '.join(f'{v:.2f}' for v in per)}]")


N = 518
probe("zeros", torch.zeros(1, 3, N, N))
probe("gray", torch.full((1, 3, N, N), 0.5))
probe("white", torch.ones(1, 3, N, N))
probe("noise", torch.randn(1, 3, N, N))
blob = torch.zeros(1, 3, N, N)
blob[:, :, 200:260, 200:260] = 1.0
probe("bright_blob", blob)
line = torch.zeros(1, 3, N, N)
line[:, :, :, 255:262] = 1.0
probe("v_line", line)

# cek bobot seg_head
sd = torch.load(CKPT, map_location="cpu", weights_only=False)
print("\nseg_head.weight abs mean:", float(sd["seg_head.weight"].abs().mean()))
print("seg_head.bias:", sd["seg_head.bias"].tolist())
print("backbone.norm.weight mean:", float(sd["backbone.norm.weight"].mean()))
