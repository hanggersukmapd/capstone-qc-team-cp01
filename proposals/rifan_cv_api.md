# PROPOSAL 2 — Real-time Defect Localization & Severity Estimation with YOLO + FastAPI

> **USANG — jangan dipakai sebagai acuan (17 Des 2026).**
> Dokumen ini ditulis sebelum pivot metode ke DINOv2 + mesin aturan + RAG.
> Isinya masih menyebut YOLO sebagai metode dan 12 kelas sebagai taksonomi.
> Acuan yang berlaku: `docs/FAKTA_PROJECT.md`, `docs/defect_taxonomy.md`,
> dan `proposals/guide_captsone/PROPOSAL_PENELITIAN_..._rev3.docx`.
> Alasan: `docs/KOREKSI_YOLO_DAN_SCOPE_20261217.md`.

**Penanggung Jawab:** Rifan
**Peran:** Deteksi Luas & Lokasi Cacat (Computer Vision + Inference API)
**Durasi:** Minggu 2–4 (mulai setelah Wafiq menyerahkan split dataset)

---

## 1. Latar Belakang

Inspeksi visual manual punya tiga kelemahan: lambat, tidak konsisten antar-inspektur, dan tidak menghasilkan data. Sistem otomatis harus menjawab tiga pertanyaan sekaligus untuk setiap produk:

1. **Ada cacat?** (klasifikasi)
2. **Di mana?** (lokalisasi — bounding box)
3. **Seberapa parah?** (severity + keputusan terima/tolak)

Ketiganya harus dijawab **cepat** (in-line dengan produksi) dan **bisa diakses sistem lain** (dashboard, MES, PLC). Karena itu model tidak cukup; perlu **inference service** yang stabil.

---

## 2. Rumusan Masalah

1. Bagaimana melatih model deteksi objek yang akurat untuk 12 kelas cacat dengan data terbatas?
2. Bagaimana mengubah output model (box + confidence) menjadi **estimasi luas cacat** dan **severity** yang bermakna?
3. Bagaimana menyajikan inferensi sebagai **API** yang bisa dipakai dashboard secara real-time?

---

## 3. Tujuan

1. Model YOLO terlatih dengan mAP50 ≥ 0.75 pada test set.
2. Pipeline post-processing: `boxes → area% → severity → verdict (OK/REVIEW/NG)`.
3. REST + WebSocket API: latency p95 < 200 ms/gambar (CPU), < 50 ms (GPU).
4. Model ter-export ke ONNX untuk deployment portable.

---

## 4. Ruang Lingkup

**In scope:**
- Deteksi objek (bounding box) 12 kelas cacat
- Estimasi luas cacat (% area gambar)
- Severity mapping berbasis rule + confidence
- FastAPI service: `/predict`, `/predict/batch`, `/ws/predict`, `/health`, `/model/info`
- Export ONNX, Docker image

**Out of scope:**
- Segmentasi piksel (mask) — fase 2
- Klasifikasi 3D / depth
- Training di edge device (hanya inference)
- Auto-retraining / MLOps pipeline penuh

---

## 5. Metodologi

### 5.1 Pemilihan Model

| Model | Params | mAP (COCO) | CPU latency | Pilihan |
|-------|--------|-----------|-------------|---------|
| YOLOv8n | 3.2M | 37.3 | ~40 ms | **Baseline (dipilih)** |
| YOLOv8s | 11.2M | 44.9 | ~90 ms | Jika akurasi kurang |
| YOLO11n | 2.6M | 39.5 | ~35 ms | Alternatif |
| RT-DETR-L | 32M | 53.0 | ~200 ms | Terlalu berat untuk CPU |

**Keputusan:** mulai YOLOv8n (ringan, cepat, cukup untuk 12 kelas dengan ~1.000 gambar). Upgrade ke YOLOv8s jika mAP50 < 0.7.

### 5.2 Training Strategy

```
Backbone: pretrained COCO (transfer learning)
Epochs: 100 (early stopping patience 20)
Batch: 16
Image size: 640
Optimizer: SGD (lr0=0.01, momentum=0.937) atau AdamW (lr0=0.001)
Augmentasi: mosaic=1.0, hflip=0.5, scale=0.5, brightness=0.2, blur=0.1
  (vertical flip OFF, rotation ±10° max)
Class weights: otomatis dari distribusi dataset
```

**Fine-tuning dua tahap (opsional, jika overfit):**
1. Freeze backbone, train head 20 epoch
2. Unfreeze semua, train 80 epoch dengan lr rendah

### 5.3 Post-processing — Dari Box ke Keputusan

Ini bagian yang membedakan project ini dari "YOLO biasa":

```
Input: list of {class, confidence, bbox(x1,y1,x2,y2)}

Step 1 — Hitung luas per box:
  area_px    = (x2-x1) * (y2-y1)
  area_pct   = area_px / (W * H) * 100

Step 2 — Severity per box (dari taksonomi Wafiq):
  severity = SEVERITY_MAP[class]   # kritis / mayor / minor

Step 3 — Skor mutu (0-100):
  penalty  = Σ (SEVERITY_WEIGHT[sev] * confidence)
  penalty += min(total_coverage * COVERAGE_FACTOR, COVERAGE_CAP)
  score    = clamp(100 - penalty, 0, 100)

Step 4 — Verdict rule-based (prioritas berurutan):
  if no boxes:                    → ACCEPT  (OK)
  elif any severity == kritis:    → REJECT  (NG — kritis)
  elif coverage >= 2.0%:          → REJECT  (NG — luas)
  elif any severity == mayor:     → REVIEW  (perlu inspektur)
  else:                           → ACCEPT  (minor, masih lolos)

Step 5 — Cap skor agar konsisten dengan verdict:
  score = min(score, SCORE_CAP[verdict])
```

**Kenapa rule-based, bukan ML untuk keputusan?**
- Keputusan QC harus **auditable** dan **bisa dijelaskan ke auditor/ISO**
- Threshold bisa diubah manajer tanpa retrain
- ML untuk deteksi (persepsi), rule untuk keputusan (kebijakan) — pemisahan yang benar

### 5.4 API Design (FastAPI)

```
POST /predict
  body: multipart/form-data (file) atau JSON {image_base64, conf_threshold?}
  response: {
    "image_size": [W, H],
    "boxes": [{class, class_id, confidence, bbox, area_pct, severity}],
    "stats": {total, counts, coverage_pct, score},
    "verdict": "ACCEPT" | "REVIEW" | "REJECT",
    "verdict_detail": "NG — CACAT KRITIS",
    "latency_ms": 42.1,
    "model": {id, version, arch}
  }

POST /predict/batch
  body: multipart (multiple files) atau JSON {images: [base64]}
  response: {results: [...], summary: {total, accept, review, reject, yield_pct}}

GET  /health          → {status, model_loaded, uptime_s}
GET  /model/info      → {id, version, classes, metrics, input_size}
POST /model/reload    → hot-reload checkpoint baru (admin)
WS   /ws/predict      → stream frame → stream result (untuk kamera live)
```

**Teknis:**
- Model di-load **sekali** saat startup (`lifespan`), disimpan di app state
- Inference dijalankan di **thread pool** (`run_in_executor`) agar tidak block event loop
- Validasi input: ukuran file, format (jpg/png/webp), resolusi minimum
- Response schema pakai Pydantic → auto-generate OpenAPI/Swagger

### 5.5 Evaluasi

| Metrik | Target | Cara Ukur |
|--------|--------|-----------|
| mAP50 | ≥ 0.75 | `model.val()` pada test set |
| mAP50-95 | ≥ 0.50 | idem |
| Precision / Recall per kelas | ≥ 0.70 | confusion matrix |
| Verdict accuracy | ≥ 0.85 | bandingkan verdict model vs label inspektur |
| Latency p50 / p95 | < 100 / < 200 ms (CPU) | benchmark 100 gambar |
| Throughput | ≥ 10 img/s (batch, CPU) | idem |

**Error analysis wajib:** confusion matrix + 20 false positive & 20 false negative teratas, dikelompokkan per kelas dan kondisi (pencahayaan, sudut).

### 5.6 Export & Deployment

```bash
# Export ONNX (portable, CPU-friendly)
yolo export model=runs/detect/train/weights/best.pt format=onnx opset=12 simplify=True

# Export TensorRT (jika ada GPU NVIDIA)
yolo export model=best.pt format=engine half=True device=0

# Docker
docker build -t qc-inference:latest src/backend
docker run -p 8000:8000 -v $(pwd)/models:/app/models qc-inference:latest
```

---

## 6. Deliverable

| # | Deliverable | Lokasi | Kriteria Selesai |
|---|-------------|--------|------------------|
| 1 | Script training | `src/ml/train.py` | Reprodusibel, argumen CLI, log ke file |
| 2 | Model terbaik | `models/best.pt` | mAP50 ≥ 0.75 di test |
| 3 | Model ONNX | `models/best.onnx` | Output sama dengan .pt (selisih < 1%) |
| 4 | Modul post-processing | `src/backend/app/core/decision.py` | Unit test lulus untuk 5 skenario verdict |
| 5 | FastAPI service | `src/backend/app/main.py` | Swagger jalan, semua endpoint teruji |
| 6 | Unit + integration test | `tests/test_api.py` | ≥ 80% coverage pada core logic |
| 7 | Benchmark report | `docs/model_evaluation.md` | mAP, latency, confusion matrix, error analysis |
| 8 | Dockerfile | `src/backend/Dockerfile` | Image < 2 GB, start < 10 s |

---

## 7. Timeline

| Minggu | Aktivitas | Output |
|--------|-----------|--------|
| 2 (hari 5–7) | Setup training env, baseline training 30 epoch di pilot set | Baseline model + kurva |
| 3 (hari 1–3) | Full training 100 epoch, hyperparameter tuning | `best.pt` v1 |
| 3 (hari 4–5) | Evaluasi, error analysis, perbaikan augmentasi | `model_evaluation.md` |
| 3 (hari 6–7) | Implementasi post-processing + unit test | `decision.py` teruji |
| 4 (hari 1–3) | Bangun FastAPI (endpoint + WebSocket) | API jalan lokal |
| 4 (hari 4–5) | Export ONNX, Dockerize, benchmark | Image siap deploy |
| 4 (hari 6–7) | Integrasi dengan frontend Sukma, fix bug | **API stabil** ✅ |

---

## 8. Risiko & Mitigasi

| Risiko | Dampak | Mitigasi |
|--------|--------|----------|
| Dataset telat dari Wafiq | Blokir total | Mulai dengan pilot set (200 img) untuk validasi pipeline |
| mAP rendah (< 0.7) | Verdict tidak akurat | Upgrade ke YOLOv8s, tambah augmentasi, cek kualitas label |
| Kelas minor tidak terdeteksi | False negative berbahaya | Class weight + lower conf threshold untuk kelas kritis |
| Latency terlalu tinggi di CPU | Tidak in-line | Batch inference, ONNX + quantization, atau GPU |
| Overfit ke kondisi pencahayaan | Gagal di lini nyata | Augmentasi agresif + test set dari kondisi berbeda |
| Model besar di Docker | Deploy lambat | Multi-stage build, model di-mount (bukan di-copy) |

---

## 9. Metrik Keberhasilan

1. mAP50 ≥ 0.75, mAP50-95 ≥ 0.50 pada test set
2. Verdict accuracy ≥ 0.85 vs inspektur manusia
3. Latency p95 < 200 ms/gambar di CPU
4. Semua endpoint API punya test otomatis dan lulus
5. ONNX output konsisten dengan PyTorch (selisih < 1%)
6. Docker image bisa jalan dengan 1 command

---

## 10. Kontribusi terhadap Sistem Keseluruhan

- **Input dari Wafiq:** `data/annotated/` + `data.yaml` + taksonomi
- **Output ke Sukma:** REST API + WebSocket + schema response (kontrak data)
- **Output ke tim:** model terlatih, benchmark, dokumentasi keputusan

Rifan adalah **titik tengah** pipeline: tanpa API yang stabil, dashboard Sukma tidak bisa dibangun; tanpa model yang akurat, keputusan QC tidak bisa dipercaya.

---

## 11. Referensi

Status verifikasi: lihat `proposals/referensi_terverifikasi.md`.

**Model**
- Oquab, M. et al. (2024). *DINOv2: Learning Robust Visual Features without Supervision*. arXiv:2304.07193. doi:10.48550/arXiv.2304.07193
- Bhatt, P. M. et al. (2021). Image-Based Surface Defect Detection Using Deep Learning: A Review. *J. Comput. Inf. Sci. Eng.*, 21(4), 040801. doi:10.1115/1.4049535 — dasar klasifikasi vs deteksi
- Redmon, J. et al. (2016). You Only Look Once. CVPR (baseline deteksi — metode lama, model utama diganti DINOv2)
- EL Ghadoui, M. et al. (2024). Smart defect detection using transfer learning in injection molding. *Int. J. Adv. Manuf. Technol.*, 133, 625–639. doi:10.1007/s00170-024-13768-5

**RAG & hybrid retrieval**
- Lewis, P. et al. (2021). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. arXiv:2005.11401.
- Cormack, G. V., Clarke, C. L. A., & Büttcher, S. (2009). Reciprocal Rank Fusion. *SIGIR '09*, 758–759. doi:10.1145/1571941.1572114

**Keputusan / API**
- Chen, T., & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. *ACM SIGKDD '16*, 785–794. doi:10.1145/2939672.2939785
- FastAPI Documentation — https://fastapi.tiangolo.com
- ISO 20457:2026 — Acceptance conditions for moulded parts (edisi 2018 withdrawn, ganti 2026)
