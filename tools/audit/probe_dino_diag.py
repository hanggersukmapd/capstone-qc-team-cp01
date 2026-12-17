"""Diagnosa: apakah sinyal hilang di backbone (wiring salah) atau decoder (training kolaps)?

Kalau fitur backbone punya variansi spasial tinggi tapi logit seg_head datar,
berarti decoder/head yang kolaps -> training gagal, bukan wiring.
Kalau backbone sendiri datar -> wiring/pos_embed salah.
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
img = cv2.resize(cv2.imread(str(p))[:, :, ::-1], (518, 518))
x = (img.astype(np.float32) / 255.0 - MEAN) / STD
x = torch.from_numpy(np.ascontiguousarray(x.transpose(2, 0, 1)))[None]

model = DINOv2Seg()
model.load_state_dict(torch.load(CKPT, map_location="cpu", weights_only=False), strict=True)
model.eval()

with torch.no_grad():
    feats, normed = model.backbone(x, return_layers=model.ADAPTER_LAYERS)
    for i, f in enumerate(feats):
        print(f"block{i}: tokens std over space = {float(f[:, 1:].std()):.3f}, "
              f"per-dim mean std = {float(f[:, 1:].std(dim=1).mean()):.3f}")
    # adapter maps
    gh = gw = 518 // 14
    maps = [model.adapters[i](model._tokens_to_map(f, (gh, gw))) for i, f in enumerate(feats)]
    for i, m in enumerate(maps):
        print(f"adapter{i}: spatial std = {float(m.std()):.3f}")
    fused = model.bottleneck_fuse(torch.cat(maps, 1))
    print(f"fused: spatial std = {float(fused.std()):.3f}")
    half = model.spatial_stem["stage_half"](x)
    quarter = model.spatial_stem["stage_quarter"](half)
    eighth = model.spatial_stem["stage_eighth"](quarter)
    import torch.nn.functional as F
    d8 = model.dec_8(torch.cat([F.interpolate(fused, size=eighth.shape[-2:], mode="bilinear", align_corners=False), eighth], 1))
    print(f"d8: spatial std = {float(d8.std()):.3f}")
    d4 = model.dec_4(torch.cat([F.interpolate(d8, size=quarter.shape[-2:], mode="bilinear", align_corners=False), quarter], 1))
    d2 = model.dec_2(torch.cat([F.interpolate(d4, size=half.shape[-2:], mode="bilinear", align_corners=False), half], 1))
    d1 = model.dec_1(d2)
    logit = model.seg_head(d1)
    print(f"d1 std = {float(d1.std()):.3f}")
    print(f"logit per-channel spatial std = {[round(float(logit[:, c].std()), 3) for c in range(4)]}")
    print(f"logit channel means = {[round(float(logit[:, c].mean()), 3) for c in range(4)]}")
    # gap between BG and best defect logit per pixel
    gap = (logit[:, 1:].max(1)[0] - logit[:, 0])
    print(f"gap(defect-BG): min={float(gap.min()):.2f} max={float(gap.max()):.2f} "
          f"frac>0={float((gap > 0).float().mean()):.4f}")
