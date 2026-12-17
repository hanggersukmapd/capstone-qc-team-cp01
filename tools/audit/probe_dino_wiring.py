import sys
from itertools import product
from pathlib import Path
import cv2, numpy as np, torch, torch.nn.functional as F

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from ml.dinov2_seg import DINOv2Seg

MEAN = np.array([0.485, 0.456, 0.406], np.float32)
STD = np.array([0.229, 0.224, 0.225], np.float32)
RAW = ROOT / "RAW_IMAGE_PARTS" / "PARTS"
CKPT = ROOT / "models" / "dinov2_semi_10shot_s42.pt"
paths = {
    "NG_minus": sorted((RAW / "PART UPPR-CVR LWR-CVR" / "NG - MINUS COLLAR").glob("*.jpg"))[0],
    "OK": sorted((RAW / "PART UPPR-CVR LWR-CVR" / "OK").glob("*.jpg"))[0],
}
model = DINOv2Seg()
model.load_state_dict(torch.load(CKPT, map_location="cpu", weights_only=False), strict=True)
model.eval()

def prep(p):
    img = cv2.resize(cv2.imread(str(p))[:, :, ::-1], (518, 518))
    x = (img.astype(np.float32) / 255.0 - MEAN) / STD
    return torch.from_numpy(np.ascontiguousarray(x.transpose(2, 0, 1)))[None]

def run(x, order, layers):
    feats, _ = model.backbone(x, return_layers=layers)
    gh = gw = 518 // 14
    maps = [model.adapters[i](model._tokens_to_map(f, (gh, gw))) for i, f in enumerate(feats)]
    fused = model.bottleneck_fuse(torch.cat(maps, 1))
    half = model.spatial_stem["stage_half"](x)
    quarter = model.spatial_stem["stage_quarter"](half)
    eighth = model.spatial_stem["stage_eighth"](quarter)
    def cat(a, b, rev):
        a = F.interpolate(a, size=b.shape[-2:], mode="bilinear", align_corners=False)
        return torch.cat([b, a], 1) if rev else torch.cat([a, b], 1)
    r8, r4, r2 = order
    d8 = model.dec_8(cat(fused, eighth, r8))
    d4 = model.dec_4(cat(d8, quarter, r4))
    d2 = model.dec_2(cat(d4, half, r2))
    return model.seg_head(model.dec_1(d2))

xs = {k: prep(v) for k, v in paths.items()}
for layers in [(3, 6, 9, 12), (2, 5, 8, 11), (1, 4, 8, 12)]:
    for order in product([0, 1], repeat=3):
        with torch.no_grad():
            stats = []
            for k, x in xs.items():
                logit = run(x, order, layers)
                pred = logit.argmax(1)
                c = torch.bincount(pred.flatten(), minlength=4)
                dp = 100.0 * (int(c.sum()) - int(c[0])) / int(c.sum())
                stats.append(f"{k}={dp:.2f}")
        print(f"layers={layers} rev{order} | {' '.join(stats)}", flush=True)
print("DONE")
