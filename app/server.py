"""Aplikasi lengkap QC: UI frontend + model DINOv2 + streaming real-time.

Gabungan (integration) layer. Jalankan:

    # Dev — mock (tanpa torch/model)
    DEMO_MODE=1 python app/server.py
    # Produksi — model nyata
    python app/server.py            # port default 8000
    # atau lewat uvicorn
    uvicorn app.server:app --host 0.0.0.0 --port 8000

Buka http://localhost:8000  -> kiosk UI (app/frontend).
Mode DETEKSI DIREKAN: START  -> kamera -> frame dikirim tiap ~0.3s ke
WebSocket /ws -> dapat hasil -> UI render bbox + verdict.
Mode UPLOAD FILE: pilih gambar -> POST /api/detect -> hasil serupa.
"""
from __future__ import annotations

import asyncio
import base64
import os
import sys
from pathlib import Path
from typing import Optional

import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

# `python app/server.py` -> sys.path[0] = app/; tambahkan root repo supaya
# `import app.model...` jalan. (uvicorn app.server:app juga aman.)
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.model.predictor import FOREGROUND_MIN_PCT, Predictor, foreground_pct
from app import store

APP_DIR = Path(__file__).resolve().parent
FRONTEND = APP_DIR / "frontend"

DEMO_MODE = os.environ.get("DEMO_MODE", "0") == "1"
# Mode REPLAY GROUND TRUTH: demo memakai label asli dataset (bukan model).
GT_MODE = os.environ.get("GT_MODE", "0") == "1"
CONF_MIN = float(os.environ.get("CONF_MIN", "0.0"))
# Ukuran input model: WS (realtime) kecil = cepat; upload besar = akurasi.
WS_IMG_SIZE = int(os.environ.get("WS_IMG_SIZE", "224"))
UPLOAD_IMG_SIZE = int(os.environ.get("UPLOAD_IMG_SIZE", "518"))

app = FastAPI(title="QC Inspeksi Cacat — Aplikasi (frontend + model)", version="1.0.0")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)

_predictor: Optional[Predictor] = None


def predictor() -> Predictor:
    global _predictor
    if _predictor is None:
        _predictor = Predictor(mock=DEMO_MODE, gt=GT_MODE)
    return _predictor


# ---------------------------------------------------------------------------
# WebSocket — deteksi real-time dari kamera UI
# ---------------------------------------------------------------------------
@app.websocket("/ws")
async def ws_predict(ws: WebSocket):
    await ws.accept()
    p = predictor()
    try:
        p.warmup()
    except FileNotFoundError as e:
        await ws.send_json({"ok": False, "error": str(e)})
        await ws.close()
        return

    while True:
        try:
            msg = await ws.receive_json()
        except WebSocketDisconnect:
            break

        kind = msg.get("type", "frame")
        if kind == "ping":
            await ws.send_json({"type": "pong"})
            continue

        b64 = msg.get("data")
        if not b64:
            await ws.send_json({"ok": False, "error": "data base64 kosong"})
            continue

        frame_i = msg.get("i", 0)
        try:
            raw = base64.b64decode(b64)
            arr = cv2_imdecode(raw)
        except Exception as e:  # noqa: BLE001
            await ws.send_json({"ok": False, "error": f"decode gagal: {e}"})
            continue
        if arr is None:
            await ws.send_json({"ok": False, "error": "frame tidak bisa dibaca"})
            continue

        # gerbang part: tidak ada objek -> skip inferensi (cepat)
        fg = foreground_pct(arr)
        if fg < FOREGROUND_MIN_PCT:
            await ws.send_json({"type": "result", "i": frame_i, "skip": "no_part",
                                "foreground_pct": fg})
            continue

        try:
            out = p.predict_bgr(arr, conf_min=CONF_MIN, size=WS_IMG_SIZE)
        except Exception as e:  # noqa: BLE001
            await ws.send_json({"ok": False, "error": f"inferensi gagal: {e}"})
            continue
        out["i"] = frame_i
        out["foreground_pct"] = fg
        try:
            store.record(out, source="live")
        except Exception:  # noqa: BLE001  — jangan rusak stream kalau DB bermasalah
            pass
        await ws.send_json(out)


# ---------------------------------------------------------------------------
# REST — upload file (foto produk) + health/taxonomy
# ---------------------------------------------------------------------------
@app.post("/api/detect")
async def detect_file(file: UploadFile = File(...)):
    """Deteksi cacat pada gambar yang di-upload. Sama payload dengan /ws."""
    raw = await file.read()
    if not raw:
        raise HTTPException(400, detail="file kosong")
    try:
        out = predictor().predict_bytes(raw, conf_min=CONF_MIN, size=UPLOAD_IMG_SIZE)
    except FileNotFoundError as e:
        raise HTTPException(503, detail={"pesan": str(e), "model": "dinov2_semi_10shot_s42"})
    except ValueError as e:
        raise HTTPException(400, detail=str(e))
    store.record(out, source="upload")
    return out


@app.get("/api/health")
def health():
    p = predictor()
    if GT_MODE:
        # Model tidak dipakai sama sekali di mode ini — jangan lapor "ready".
        model_state, model_error = "not_used_ground_truth", None
    else:
        try:
            p.warmup()
            model_state = "ready"
            model_error = None
        except FileNotFoundError as e:
            model_state = "missing"
            model_error = str(e)
        except Exception as e:  # noqa: BLE001 - torch hilang, bobot rusak, dll.
            model_state = "error"
            model_error = f"{type(e).__name__}: {e}"
        if model_state == "ready":
            # Checkpoint yang dikenal degenerate (head kolaps -> selalu
            # Background) jangan dilaporkan sebagai "ready" tanpa peringatan:
            # UI/klien bisa salah mengambilnya sebagai model siap pakai.
            try:
                from app.model.predictor import is_known_degenerate

                if is_known_degenerate(p.ckpt):
                    model_state = "ready_degenerate"
                    model_error = (
                        "Checkpoint terdeteksi degenerate: prediksi selalu Background "
                        "-> semua part ACCEPT. Lihat docs/audit_dinov2_semi_10shot.md"
                    )
            except Exception:  # noqa: BLE001 - pemeriksaan bersifat opsional
                pass
    return {
        "status": "ok",
        "demo_mode": DEMO_MODE,
        "gt_mode": GT_MODE,
        "mode": "ground_truth" if GT_MODE else ("mock" if DEMO_MODE else "model"),
        "model": "ground_truth" if GT_MODE else ("mock" if DEMO_MODE else p.ckpt.stem),
        "model_state": model_state,
        "model_error": model_error,
        "foreground_min_pct": FOREGROUND_MIN_PCT,
        "ws_img_size": WS_IMG_SIZE,
        "upload_img_size": UPLOAD_IMG_SIZE,
    }


@app.get("/api/dashboard")
def dashboard(days: int = 7, source: str = "all"):
    # source="model" -> saring keluar data demo (gt_demo/mock/upload) untuk audit.
    return store.summary(days=days, source=None if source == "all" else source)


@app.get("/api/taxonomy")
def taxonomy():
    from shared.constants import CLASS_INFO, CLASS_NAMES

    return [{"class_name": n, **CLASS_INFO[n]} for n in CLASS_NAMES]


# ---------------------------------------------------------------------------
# MODE REPLAY GROUND TRUTH (GT_MODE=1)
# Demo memakai LABEL ASLI dataset, bukan prediksi model. Disediakan supaya
# alur QC (verdict, rule engine, dashboard) bisa didemokan jujur selagi
# checkpoint model masih diperbaiki.
# ---------------------------------------------------------------------------
@app.get("/api/gt/samples")
def gt_samples(per_class: int = 3):
    """Sampel gambar per kelas untuk dipilih di UI demo."""
    if not GT_MODE:
        raise HTTPException(404, detail="GT_MODE tidak aktif")
    from app.gt_index import build_index

    per_class = max(1, min(int(per_class), 20))
    buckets: dict[str, list[dict]] = {}
    for name, meta in build_index().items():
        b = buckets.setdefault(meta["label"], [])
        if len(b) < per_class:
            b.append({"filename": name, "label": meta["label"], "part": meta["part"]})
    return {"mode": "ground_truth",
            "total_labeled": sum(1 for _ in build_index()),
            "samples": buckets}


@app.get("/api/gt/image/{filename}")
def gt_image(filename: str):
    """Sajikan gambar dataset asli untuk preview di UI demo."""
    if not GT_MODE:
        raise HTTPException(404, detail="GT_MODE tidak aktif")
    from fastapi.responses import FileResponse as _FR

    meta = predictor().gt_lookup(filename)
    if meta is None:
        raise HTTPException(404, detail=f"'{filename}' tidak ada di dataset")
    return _FR(meta["path"])


@app.post("/api/gt/detect")
def gt_detect(body: dict):
    """Verdict dari label asli. Body: {filename} atau {label}."""
    if not GT_MODE:
        raise HTTPException(404, detail="GT_MODE tidak aktif")
    filename = (body or {}).get("filename")
    label = (body or {}).get("label")
    if not filename and not label:
        raise HTTPException(400, detail="butuh 'filename' atau 'label'")
    try:
        out = predictor().predict_gt(filename or "", label=label,
                                     part=(body or {}).get("part"))
    except KeyError as e:
        raise HTTPException(404, detail=str(e))
    store.record(out, source="gt_demo", part=out.get("part"))
    return out


# ---------------------------------------------------------------------------
# Dashboard & ekspor. Route HARUS didaftarkan SEBELUM mount StaticFiles("/"),
# sebab mount("/") menelan semua path yang belum cocok (menyebabkan 404).
# ---------------------------------------------------------------------------
@app.get("/dashboard")
def dashboard_page():
    return FileResponse(str(FRONTEND / "dashboard.html"))


@app.get("/api/export.csv")
def export_csv():
    """Riwayat inspeksi mentah untuk dibuka di Excel / dilampirkan ke laporan."""
    import csv
    import io

    from fastapi.responses import Response

    rows = store.export_rows()
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\r\n")
    w.writerow(["id", "waktu", "sumber", "verdict", "skor", "part",
                "jumlah_cacat", "kelas_cacat", "infer_ms"])
    for r in rows:
        w.writerow([r["id"], r["ts"], r["source"], r["verdict"], r["score"],
                    r["part"], r["n_defects"], r["classes"] or "", r["infer_ms"]])
    # BOM supaya Excel di Windows membaca UTF-8 dengan benar.
    return Response(
        "\ufeff" + buf.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="riwayat_inspeksi.csv"'},
    )


@app.get("/")
def root():
    return FileResponse(str(FRONTEND / "index.html"))


# Mount statis ditaruh PALING AKHIR: mount("/") menangkap semua path yang tidak
# cocok dengan route di atasnya, jadi kalau ditaruh lebih awal /dashboard -> 404.
app.mount("/", StaticFiles(directory=str(FRONTEND), html=True), name="ui")


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def cv2_imdecode(raw: bytes) -> Optional[np.ndarray]:
    import cv2

    return cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)


def _main():
    import uvicorn

    port = int(os.environ.get("PORT", "8000"))
    mode_label = "ground_truth" if GT_MODE else ("mock" if DEMO_MODE else "model")
    print(f"QC app @ http://localhost:{port}  (mode={mode_label})")
    uvicorn.run(app, host="0.0.0.0", port=port)


if __name__ == "__main__":
    _main()
