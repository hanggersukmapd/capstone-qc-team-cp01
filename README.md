# Capstone QC Team — Explainable Quality Control & Smart Manufacturing Dashboard

> **USANG — jangan dipakai sebagai acuan (17 Des 2026).**
> Dokumen ini ditulis sebelum pivot metode ke DINOv2 + mesin aturan + RAG.
> Isinya masih menyebut YOLO sebagai metode dan 12 kelas sebagai taksonomi.
> Acuan yang berlaku: `docs/FAKTA_PROJECT.md`, `docs/defect_taxonomy.md`,
> dan `proposals/guide_captsone/PROPOSAL_PENELITIAN_..._rev3.docx`.
> Alasan: `docs/KOREKSI_YOLO_DAN_SCOPE_20261217.md`.

**Anggota Tim:**
- **Wafiq** — Dataset & Anotasi (Labeling Manual: Cacat / Bukan Cacat)
- **Sukma** — Dashboard & UI/UX Web (Tampilan Inspeksi, Laporan, Admin)
- **Rifan** — Deteksi Luas & Lokasi Cacat (Computer Vision + YOLO)

---

## Arsitektur Singkat

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   WAFIQ         │     │   RIFAN         │     │   SUKMA         │
│   Dataset       │────▶│   Model YOLO    │────▶│   Frontend      │
│   Anotasi       │     │   Deteksi       │     │   Dashboard     │
│   (Label Studio)│     │   (FastAPI)     │     │   (React/Next)  │
└─────────────────┘     └─────────────────┘     └─────────────────┘
        │                       │                       │
        ▼                       ▼                       ▼
   data/annotated         models/best.pt           API Calls
   (YOLO format)          ONNX/TensorRT            WebSocket
                                                        │
                                               ┌────────▼────────┐
                                               │  Laporan &      │
                                               │  Analitik QC    │
                                               └─────────────────┘
```

**Alur Data:**
1. Wafiq anotasi gambar → `data/annotated/` (format YOLO: images/ + labels/)
2. Rifan training YOLO → `models/best.pt` + export ONNX
3. Rifan serve inference via FastAPI (`/predict`, `/health`)
4. Sukma bangun dashboard React → konsumsi API Rifan → tampilkan bounding box, luas cacat, verdict, laporan

---

## Stack Teknologi (Dipilih untuk Aman 3 Orang)

| Layer | Teknologi | Alasan |
|-------|-----------|--------|
| **CV Model** | YOLOv8n/YOLO11n (Ultralytics) | Ringan, cepat di CPU, export ONNX mudah |
| **Backend API** | FastAPI + Uvicorn | Async, auto-docs (Swagger), mudah di-deploy |
| **Frontend** | Next.js 14 (App Router) + TypeScript + Tailwind | Modern, SSR/SSG, Type-safe, deployment gratis (Vercel) |
| **Anotasi** | Label Studio (Docker) | Web-based, multi-user, export YOLO native |
| **Database** | SQLite (lokal) → PostgreOps (prod) | Ringan, zero-config untuk dev |
| **Container** | Docker Compose | Satu command jalanin semua service |

---

## Struktur Folder

```
capstone-qc-team/
├── docs/                    # Dokumentasi arsitektur, API spec, ERD
├── proposals/               # 3 proposal per orang + 1 proposal gabungan
├── src/
│   ├── backend/             # FastAPI (Rifan)
│   │   ├── app/
│   │   │   ├── api/         # routes: predict, health, models
│   │   │   ├── core/        # config, model loader, inference
│   │   │   ├── schemas/     # Pydantic models
│   │   │   └── main.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   ├── frontend/            # Next.js (Sukma)
│   │   ├── src/app/         # App Router pages
│   │   ├── src/components/  # UI components (DetectionView, ReportTable, Charts)
│   │   ├── src/lib/         # API client, utils
│   │   ├── Dockerfile
│   │   └── package.json
│   ├── ml/                  # Training & Export (Rifan + Wafiq)
│   │   ├── train.py         # YOLO training script
│   │   ├── export_onnx.py   # Export ke ONNX/TensorRT
│   │   ├── evaluate.py      # mAP, confusion matrix
│   │   └── data.yaml        # Dataset config
│   └── shared/              # Kode bersama
│       ├── schemas.py       # Shared Pydantic/TypeScript types
│       └── constants.py     # Class names, severity mapping
├── data/
│   ├── raw/                 # Gambar mentah (Wafiq upload)
│   ├── annotated/           # Hasil anotasi Label Studio → YOLO format
│   │   ├── images/{train,val,test}/
│   │   └── labels/{train,val,test}/
│   └── processed/           # Augmented/preprocessed (optional)
├── models/                  # Checkpoint .pt, .onnx, engine
├── notebooks/               # EDA, analisis dataset, SHAP exploration
├── tests/                   # Unit & integration tests
├── scripts/                 # Utility scripts (convert, split, audit)
└── docker-compose.yml       # Orchestration semua service
```

---

## Urutan Pengerjaan (Critical Path)

```
WEEK 1-2:  WAFIQ (Foundation)
├── Setup Label Studio (Docker)
├── Upload gambar raw ke data/raw/
├── Anotasi: bounding box + label "cacat" / "bukan_cacat" (binary) 
│   atau multi-kelas sesuai kebutuhan
├── Export YOLO format ke data/annotated/
├── Split train/val/test (80/10/10, seed 42)
└── Buat data.yaml

WEEK 2-3:  RIFAN (Model & API) — BISA PARALEL DENGAN WAFIQ MENYELESAIKAN SPLIT
├── Training YOLOv8n pada data/annotated/
├── Evaluasi: mAP50, mAP50-95, per-class metrics
├── Export best.pt → ONNX (opsional TensorRT untuk GPU)
├── Bangun FastAPI:
│   ├── POST /predict (image → boxes, area_pct, severity, verdict)
│   ├── GET  /health
│   ├── GET  /model/info
│   └── WebSocket /ws/predict (untuk video stream)
├── Unit test API
└── Dockerize backend

WEEK 3-4:  SUKMA (Dashboard) — SETELAH API RIFAN SIAP (minimal /predict + /health)
├── Init Next.js + Tailwind + TypeScript
├── Buat halaman:
│   ├── /inspeksi — Upload gambar/kamera → tampilkan overlay box + verdict
│   ├── /batch — Multiple upload + tabel ringkasan
│   ├── /laporan — Filter tanggal/shift → ekspor PDF/CSV
│   ├── /analytics — Trend reject rate, top defect, OEE proxy
│   └── /admin — Model version, threshold config
├── Integrasi API Rifan (SWR/React Query)
├── Dockerize frontend
└── E2E test flow inspeksi → laporan

WEEK 4-5:  INTEGRASI & POLISH (SEMUA)
├── Docker Compose up -d (semua service jalan bersama)
├── Load test API (locust/k6)
├── Dokumentasi API (Swagger auto + manual)
├── Finalisasi 3 proposal individual + 1 proposal gabungan
└── Rehearsal demo
```

---

## Deliverables per Orang

| Orang | Deliverable Utama | File/Folder Kunci |
|-------|-------------------|-------------------|
| **Wafiq** | Dataset siap train + dokumen klasifikasi cacat | `data/annotated/`, `docs/defect_taxonomy.md`, `proposals/wafiq_dataset.md` |
| **Rifan** | Model terbaik + FastAPI inference service | `models/best.pt`, `src/backend/`, `proposals/rifan_cv_api.md` |
| **Sukma** | Dashboard web produksi-ready | `src/frontend/`, `proposals/sukma_dashboard.md` |
| **Tim** | Proposal gabungan + arsitektur sistem | `proposals/team_unified.md`, `docs/architecture.md` |

---

## Proposal Individual — Fokus Masing-Masing

### 1. Wafiq — *Dataset Construction & Defect Taxonomy for Injection Molding QC*
- Masalah: Kualitas dataset menentukan kualitas model
- Solusi: Label Studio workflow, taksonomi cacat 2-level (binary → multi-class), audit kualitas anotasi (IoU inter-annotator)
- Metrik: Jumlah gambar, distribusi kelas, Cohen's kappa antar anotator

### 2. Rifan — *Real-time Defect Localization & Severity Estimation with YOLO + FastAPI*
- Masalah: Butuh deteksi lokasi + luas cacat + keputusan NG/OK real-time
- Solusi: YOLOv8n/11n + post-processing (area %, severity mapping, verdict rule-based) + FastAPI async inference
- Metrik: mAP50, latency (ms/img), FPS, akurasi verdict vs ground truth

### 3. Sukma — *Explainable QC Dashboard for Smart Manufacturing: Real-time Inspection, Reporting & Analytics*
- Masalah: Operator & manajer butuh visibilitas kualitas produksi, bukan cuma bounding box
- Solusi: Next.js dashboard dengan inspeksi real-time, laporan per batch/shift, analitik tren (reject rate, Pareto defect, OEE proxy), explainability overlay (SHAP-ready untuk future)
- Metrik: Time-to-inspection, report generation time, usability score

---

## Proposal Gabungan (Team)

**Judul:** *Explainable Quality Control & Smart Manufacturing Dashboard for Plastic Injection Molding*

**Kontribusi:**
1. Dataset baru anotasi manual berkualitas tinggi (Wafiq)
2. Pipeline CV end-to-end: training → export → serving API (Rifan)
3. Dashboard web produksi-ready dengan explainability & analitik (Sukma)
4. Arsitektur microservice terpisah (data, model, UI) → skalabel, maintainable

**Novelty vs Project Lama:**
- Project lama: Monolith Gradio + YOLO only
- Project ini: **Modular architecture** (FastAPI + Next.js), **dataset baru**, **binary→multi-class taxonomy**, **severity+verdict rule engine**, **analytics dashboard**, **containerized deployment**

---

## Quick Start (Setelah Semua Selesai)

```bash
# Clone & masuk folder
cd capstone-qc-team

# Jalankan semua service
docker-compose up -d --build

# Akses:
# Frontend (Sukma):     http://localhost:3000
# Backend API (Rifan):  http://localhost:8000/docs  (Swagger UI)
# Label Studio (Wafiq): http://localhost:8080
```

---

## Catatan untuk Dosen

- Pembagian tugas **jelas, tidak overlap**, tapi **saling tergantung** (dependency chain)
- Setiap orang punya **proposal sendiri** yang bisa dinilai individu + **proposal tim** untuk nilai kelompok
- Stack **modern & industri-relevant** (FastAPI, Next.js, Docker, YOLO, ONNX)
- Bisa di-extend: SHAP explainability, OEE integration, multi-camera, edge deployment