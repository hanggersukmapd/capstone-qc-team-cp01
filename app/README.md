# app/ — Aplikasi QC (frontend + model + gabungan)

Folder baru berisi hasil pemisahan frontend, model, dan integrasinya.

```
app/
  frontend/          UI kiosk (statis: HTML/CSS/JS) — TIDAK tahu soal model
    index.html
    styles.css
    app.js           kamera live (WS) + upload file (REST)
    contract.js      label/kategori/severity kelas cacat
  model/             inferensi murni — TIDAK tahu soal UI
    predictor.py     Predictor: predict_bgr / predict_bytes -> payload
  server.py          GABUNGAN: sajikan frontend + jalankan model + streaming
  selfcheck.py       uji /api/detect + /ws (mode mock)
  selfcheck_model.py uji /ws dengan checkpoint nyata
```

## Jalankan

```bash
# mode DEMO (tanpa torch/checkpoint) — alur UI bisa dilihat dulu
DEMO_MODE=1 python app/server.py
# buka http://localhost:8000

# mode PRODUKSI (model asli)
python app/server.py
# atau: uvicorn app.server:app --host 0.0.0.0 --port 8000
```

Butuh `cv2`, `torch`, `fastapi`, `uvicorn`, `websockets` (ikutilah
`requirements-rag.txt`; venv repo saat ini belum berisi cv2/torch — pakai
python yang punya paket tersebut).

## Dua cara deteksi

| Mode | Alur | Endpoint | Ukuran input |
|------|------|----------|--------------|
| Realtime | START → kamera → frame tiap ~300 ms | `WS /ws` | `WS_IMG_SIZE`=224 (cepat) |
| Upload | pilih file gambar → hasil + modal | `POST /api/detect` | `UPLOAD_IMG_SIZE`=518 (akurat) |

Payload sama dari kedua jalur:

```json
{"ok": true, "model": "dinov2_semi_10shot_s42", "mock": false,
 "boxes": [{"class_name": "short_shot", "confidence": 0.82,
            "area_pct": 1.4, "bbox": [x, y, w, h]}],
 "stats": {"total": 1, "coverage_pct": 1.4},
 "verdict": {"verdict": "REJECT", "detail": "...", "score": 49, "rules": [...]},
 "infer_ms": 810.5}
```

`bbox` relatif 0..1 terhadap gambar → UI langsung menggambar kotak.

## Environment variable

| Var | Default | Fungsi |
|-----|---------|--------|
| `DEMO_MODE` | `0` | `1` = payload palsu ditandai `mock:true` |
| `PORT` | `8000` | port server |
| `CONF_MIN` | `0.0` | saring box di bawah confidence ini |
| `WS_IMG_SIZE` | `224` | sisi input model untuk realtime |
| `UPLOAD_IMG_SIZE` | `518` | sisi input model untuk upload |
| `FG_MIN_PCT` | `2.0` | % area minimal supaya frame dianggap "ada part" |

## Catatan kinerja (CPU)

Checkpoint DINOv2-seg ~5.1 s/frame @518, ~0.8 s/frame @224 (4 thread).
Upload pakai 518 (akurasi), realtime pakai 224. Naikkan `WS_IMG_SIZE` kalau
akurasi realtime kurang; turunkan kalau latency terlalu tinggi.

## Status model

Checkpoint `models/dinov2_semi_10shot_s42.pt` saat ini degenerate
(lihat `docs/audit_dinov2_semi_10shot.md`) → selalu `boxes=[]` → ACCEPT.
Adapter sudah benar; hasil langsung berubah begitu checkpoint terlatih dipakai.
