"""Layer MODEL — satu pintu untuk semua prediksi cacat.

Dipakai oleh app/server.py (frontend + model) dan bisa dipakai standalone:

    from app.model.predictor import Predictor
    p = Predictor()
    hasil = p.predict_bgr(img_bgr)      # -> dict payload siap dikirim ke UI

Isi payload (kontrak ke frontend):
    {
      "ok": True,
      "model": "dinov2_semi_10shot_s42" | "mock",
      "mock": False,
      "boxes": [{class_name, confidence, area_pct, bbox:[x,y,w,h] 0..1}],
      "stats": {"total": n, "coverage_pct": x},
      "verdict": {"verdict": ACCEPT|REVIEW|REJECT, "detail", "score", "rules", ...},
      "infer_ms": 123.4
    }

Catatan jujur: checkpoint di models/ saat ini degenerate (lihat
docs/audit_dinov2_semi_10shot.md) -> boxes selalu kosong -> ACCEPT.
Kode di sini otomatis ikut sehat begitu checkpoint terlatih dipakai.
"""
from __future__ import annotations

import functools
import os
import sys
import time
from pathlib import Path
from typing import Optional

import numpy as np

APP_DIR = Path(__file__).resolve().parents[1]      # app/
ROOT = APP_DIR.parent                              # root repo
for _p in (str(ROOT / "src"), str(ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from shared.constants import CLASS_INFO, decide  # noqa: E402

# Bobot model -> nama kelas kontrak (index 0 = Background, dibuang).
MODEL_CLASS_MAP = {1: "short_shot", 2: "flash", 3: "minus_collar"}

# Deteksi "ada part" pakai selisih terhadap latar (untuk mode kamera live).
# Cukup untuk gerbang: tidak ada part -> tidak perlu inferensi.
FOREGROUND_MIN_PCT = float(os.environ.get("FG_MIN_PCT", "2.0"))


def _classify_boxes(boxes: list[dict]) -> dict:
    """boxes -> verdict kontrak. Frontend memakai `verdict`/`rules` ini apa adanya."""
    return decide(boxes)


# Area tampilan untuk mode replay GT. Dataset TIDAK punya bounding box, jadi
# angka ini bukan hasil ukur model — hanya supaya rule engine `decide()` punya
# masukan coverage dan UI bisa menggambar kotak indikatif. Diberi tanda
# `area_source="estimasi_tampilan"` di payload supaya tidak salah dibaca.
_GT_AREA_PCT = {"kritis": 2.4, "mayor": 1.2, "minor": 0.6}


def _gt_box(class_name: str) -> dict:
    """Box indikatif dari label ground truth (bukan deteksi model)."""
    sev = CLASS_INFO.get(class_name, {}).get("severity", "minor")
    area = _GT_AREA_PCT.get(sev, 1.0)
    # posisi tengah-ish supaya terlihat jelas di preview; tetap relatif 0..1
    side = area ** 0.5 / 100 ** 0.5
    return {
        "class_name": class_name,
        # confidence=1.0 karena label QC asli dianggap benar; BUKAN output model.
        # `confidence_display` None supaya UI tidak menulis "100%" seperti prediksi.
        "confidence": 1.0,
        "confidence_display": None,
        "area_pct": area,
        "bbox": [round(0.5 - side / 2, 3), round(0.45 - side / 2, 3),
                 round(side, 3), round(side, 3)],
        "area_source": "estimasi_tampilan",
    }


def foreground_pct(img_bgr: np.ndarray) -> float:
    """% area yang beda jauh dari warna latar (median tepi gambar)."""
    import cv2

    h, w = img_bgr.shape[:2]
    small = cv2.resize(img_bgr, (160, 160), interpolation=cv2.INTER_AREA)
    edge = np.concatenate([
        small[:8].reshape(-1, 3), small[-8:].reshape(-1, 3),
        small[:, :8].reshape(-1, 3), small[:, -8:].reshape(-1, 3),
    ])
    bg = np.median(edge, axis=0)
    diff = np.abs(small.astype(np.int16) - bg.astype(np.int16)).sum(axis=2)
    return round(100.0 * float((diff > 60).mean()), 2)


class Predictor:
    """Pembungkus model. Model dimuat sekali (lazy), aman dipanggil dari thread."""

    def __init__(self, mock: Optional[bool] = None, ckpt: Optional[str] = None,
                 gt: Optional[bool] = None):
        self.mock = (os.environ.get("DEMO_MODE", "0") == "1") if mock is None else mock
        # Mode REPLAY GROUND TRUTH: label diambil dari nama folder dataset asli.
        # Bukan prediksi model — dipakai demo saat checkpoint belum sehat.
        self.gt = (os.environ.get("GT_MODE", "0") == "1") if gt is None else gt
        self.ckpt = Path(ckpt) if ckpt else ROOT / "models" / "dinov2_semi_10shot_s42.pt"
        self._loaded = False
        self._load_error: Optional[str] = None
        self._gt_index: Optional[dict] = None

    # -- model mentah -----------------------------------------------------
    def _ensure_model(self):
        if self._loaded or self.mock:
            return
        if not self.ckpt.exists():
            self._load_error = f"Checkpoint tidak ada: {self.ckpt}"
            raise FileNotFoundError(self._load_error)
        import torch
        from ml.dinov2_seg import DINOv2Seg

        m = DINOv2Seg()
        m.load_state_dict(torch.load(self.ckpt, map_location="cpu", weights_only=False),
                          strict=True)
        m.eval()
        self._torch = torch
        self._model = m
        self._loaded = True

    def _raw_mask(self, img_bgr: np.ndarray, size: Optional[int] = None):
        """-> (mask HxW uint8 indeks kelas, prob CxHxW float32)."""
        import cv2
        import torch
        from ml.infer import IMG_MEAN, IMG_SIZE, IMG_STD

        n = size or IMG_SIZE
        self._ensure_model()
        img = cv2.resize(img_bgr[:, :, ::-1], (n, n))
        x = (img.astype(np.float32) / 255.0 - IMG_MEAN) / IMG_STD
        x = np.ascontiguousarray(x.transpose(2, 0, 1))[None]
        with torch.no_grad():
            logit = self._model(torch.from_numpy(x))
        prob = logit.softmax(1)[0].numpy()
        return logit.argmax(1)[0].numpy().astype(np.uint8), prob

    # -- replay ground truth ----------------------------------------------
    def _gt_load(self):
        if self._gt_index is None:
            from app.gt_index import build_index

            self._gt_index = build_index()
        return self._gt_index

    def gt_lookup(self, filename: str) -> Optional[dict]:
        """Cari label asli untuk nama file dataset. None kalau tidak dikenal."""
        return self._gt_load().get(filename)

    def predict_gt(self, filename: str, label: Optional[str] = None,
                   part: Optional[str] = None) -> dict:
        """Payload dari LABEL ASLI dataset (bukan prediksi model).

        `boxes` kosong secara sengaja: dataset dilabeli per-gambar, jadi tidak
        ada lokasi cacat yang boleh diklaim. UI menampilkan verdict + kelas.
        """
        t0 = time.perf_counter()
        meta = self.gt_lookup(filename) if label is None else None
        lab = label or (meta or {}).get("label")
        if lab is None:
            raise KeyError(f"label untuk '{filename}' tidak ada di dataset")
        part_name = part or (meta or {}).get("part")

        boxes = [] if lab == "OK" else [_gt_box(lab)]
        return self._payload(boxes, t0, mock=False, gt=True,
                             extra={"label": lab, "part": part_name,
                                    "filename": filename})

    # -- prediksi ---------------------------------------------------------
    def predict_bgr(self, img_bgr: np.ndarray, conf_min: float = 0.0,
                    size: Optional[int] = None) -> dict:
        """size: sisi model input. 518 = akurasi (upload), lebih kecil = lebih cepat
        (realtime). Resolusi mask ikut size, bbox tetap relatif 0..1."""
        t0 = time.perf_counter()
        if self.gt:
            raise RuntimeError("Predictor dalam GT_MODE — pakai predict_gt(nama_file)")
        if self.mock:
            boxes = [{"class_name": "short_shot", "confidence": 0.82, "area_pct": 1.4,
                      "bbox": [0.30, 0.32, 0.14, 0.11]},
                     {"class_name": "flash", "confidence": 0.61, "area_pct": 0.3,
                      "bbox": [0.60, 0.55, 0.09, 0.07]}]
            return self._payload(boxes, t0, mock=True)

        from ml.infer import mask_to_boxes

        mask, prob = self._raw_mask(img_bgr, size=size)
        boxes = mask_to_boxes(mask, prob)
        if conf_min > 0:
            boxes = [b for b in boxes if b["confidence"] >= conf_min]
        return self._payload(boxes, t0, mock=False)

    def predict_bytes(self, raw: bytes, conf_min: float = 0.0,
                      size: Optional[int] = None) -> dict:
        """Untuk upload file (JPG/PNG/BMP/WebP)."""
        import cv2

        if not raw:
            raise ValueError("file kosong")
        arr = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
        if arr is None:
            raise ValueError("gambar tidak bisa dibaca (format tidak didukung?)")
        return self.predict_bgr(arr, conf_min=conf_min, size=size)

    # -- bantu ------------------------------------------------------------
    def _payload(self, boxes: list[dict], t0: float, mock: bool, gt: bool = False,
                 extra: Optional[dict] = None) -> dict:
        out = {
            "ok": True,
            "model": "ground_truth" if gt else ("mock" if mock else self.ckpt.stem),
            "mock": mock,
            "source": "ground_truth" if gt else "model",
            "boxes": boxes,
            "stats": {"total": len(boxes),
                      "coverage_pct": round(sum(b["area_pct"] for b in boxes), 3)},
            "verdict": _classify_boxes(boxes),
            "infer_ms": round((time.perf_counter() - t0) * 1000, 1),
        }
        if extra:
            out.update(extra)
        return out

    def warmup(self) -> None:
        if not self.mock and not self.gt:
            self._ensure_model()


@functools.lru_cache(maxsize=8)
def is_known_degenerate(ckpt: Path) -> bool:
    """Uji cepat: apakah checkpoint selalu memprediksi Background?

    Tidak menebak dari nama berkas. Model dijalankan pada dua input yang
    saling bertentangan (hitam pekat vs putih pekat); kalau argmax sama-sama
    kelas Background di kedua input, head-nya kolaps.

    `ponytail:` 1 forward pass per input, ~2 detik di CPU. Cukup untuk
    memisahkan "model hidup" dari "model buta". Batas: model yang sangat bagus
    memang bisa memberi BG dominan pada citra sintetis — karena itu dipakai
    DUA input ekstrem, bukan citra asli.
    """
    try:
        import numpy as np

        p = Predictor(mock=False)
        p.ckpt = Path(ckpt)
        p._ensure_model()
        masks = []
        for val in (0, 255):
            img = np.full((518, 518, 3), val, np.uint8)
            mask, _ = p._raw_mask(img)
            masks.append(int(np.bincount(mask.ravel()).argmax()))
        return masks[0] == 0 and masks[1] == 0
    except Exception:  # noqa: BLE001 - kalau tak bisa diuji, jangan mengklaim
        return False


if __name__ == "__main__":
    # self-check cepat dengan citra sintetis.
    p = Predictor(mock=True)
    out = p.predict_bgr(np.zeros((480, 640, 3), np.uint8))
    assert out["boxes"] and out["verdict"]["verdict"] == "REJECT", out
    print("predictor self-check OK:", out["verdict"]["verdict"], out["stats"])
