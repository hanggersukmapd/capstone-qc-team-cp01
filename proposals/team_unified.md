# PROPOSAL GABUNGAN (TIM) — Explainable Quality Control & Smart Manufacturing Dashboard for Plastic Injection Molding

> **USANG — jangan dipakai sebagai acuan (17 Des 2026).**
> Dokumen ini ditulis sebelum pivot metode ke DINOv2 + mesin aturan + RAG.
> Isinya masih menyebut YOLO sebagai metode dan 12 kelas sebagai taksonomi.
> Acuan yang berlaku: `docs/FAKTA_PROJECT.md`, `docs/defect_taxonomy.md`,
> dan `proposals/guide_captsone/PROPOSAL_PENELITIAN_..._rev3.docx`.
> Alasan: `docs/KOREKSI_YOLO_DAN_SCOPE_20261217.md`.

**Tim:** Wafiq · Sukma · Rifan
**Mata Kuliah:** Capstone 3
**Durasi:** 5 minggu

---

## 1. Judul & Ringkasan

**Explainable Quality Control & Smart Manufacturing Dashboard for Plastic Injection Molding**

Sistem inspeksi kualitas otomatis end-to-end: dari anotasi dataset, training model deteksi cacat, penyajian inferensi sebagai API, hingga dashboard web yang menampilkan hasil inspeksi, menjelaskan keputusan, dan menghasilkan laporan produksi.

**Satu kalimat nilai:** *Mengubah inspeksi visual manual yang lambat dan subjektif menjadi keputusan ACCEPT/REVIEW/REJECT yang real-time, terukur, dan bisa diaudit.*

---

## 2. Latar Belakang & Urgensi

Inspeksi kualitas visual di industri plastik masih dominan manual. Konsekuensinya:

- **Inkonsisten** — dua inspektur bisa beda keputusan untuk produk yang sama
- **Tidak terdokumentasi** — keputusan tidak menghasilkan data, tidak bisa dianalisis trennya
- **Lambat** — batas laju inspeksi manusia ~2–3 detik/produk
- **Tidak explainable** — ketika produk ditolak, tidak ada rekam jejak *mengapa*

Industri 4.0 menuntut quality control yang **terukur, terdokumentasi, dan dapat dijelaskan**. Project ini menjawab itu dengan tiga pilar: dataset berkualitas, model deteksi yang akurat, dan dashboard yang transparan.

---

## 3. Rumusan Masalah

1. Bagaimana membangun dataset cacat plastik dengan taksonomi konsisten dan kualitas terukur?
2. Bagaimana mendeteksi lokasi dan luas cacat secara akurat dan cepat, lalu menerjemahkannya menjadi keputusan mutu yang dapat diaudit?
3. Bagaimana menyajikan hasil inspeksi dan analitik kualitas dalam antarmuka yang bisa dipakai operator, supervisor, sekaligus manajer?

---

## 4. Tujuan

1. Dataset anotasi baru ≥ 800 gambar, 12 kelas cacat, Cohen's κ ≥ 0.75
2. Model YOLO dengan mAP50 ≥ 0.75, verdict accuracy ≥ 0.85 vs inspektur
3. API inference (FastAPI + ONNX) latency p95 < 200 ms di CPU
4. Dashboard web (Next.js) 5 halaman dengan explainability + laporan PDF
5. Sistem ter-containerisasi: satu `docker-compose up` menjalankan semuanya

---

## 5. Arsitektur Sistem

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   WAFIQ      │    │   RIFAN      │    │   SUKMA      │
│              │    │              │    │              │
│  Dataset     │───▶│  YOLOv8n     │───▶│  Next.js 14  │
│  Anotasi     │    │  Training    │    │  Dashboard   │
│  Taksonomi   │    │  Post-process│    │  UI/UX       │
│  Split       │    │  FastAPI     │    │  Reporting   │
└──────────────┘    └──────────────┘    └──────────────┘
   data/            models/ + api/         frontend/
      │                   │                     │
      └───────────────────┴─────────────────────┘
                          │
                   docker-compose up
                          │
        ┌─────────────────┴─────────────────┐
        │   Operator · Supervisor · Manajer │
        └───────────────────────────────────┘
```

**Data flow:**

```
Gambar mentah
  → [Wafiq] anotasi manual (bounding box, 12 kelas)
  → [Wafiq] split 80/10/10 + data.yaml
  → [Rifan] training YOLO → best.pt → export ONNX
  → [Rifan] FastAPI: image → boxes → area% → severity → verdict
  → [Sukma] dashboard: render box, jelaskan keputusan, agregasi, laporan PDF
```

**Pemisahan tanggung jawab yang tegas:**

| Layer | Pemilik | Kontrak |
|-------|---------|---------|
| Data & label | Wafiq | `data/annotated/` + `data.yaml` + `defect_taxonomy.md` |
| Model & API | Rifan | REST/WS + schema JSON yang didokumentasikan |
| Presentasi | Sukma | Konsumen API, tidak mengubah data |

Kontrak data disepakati **sebelum** implementasi (di `src/shared/schemas.py`) sehingga ketiga pekerjaan bisa berjalan paralel.

---

## 6. Kebaruan (Novelty)

| Aspek | Project serupa / project lama | Project ini |
|-------|-------------------------------|-------------|
| Arsitektur | Monolit Gradio (Python UI) | **Microservice**: FastAPI + Next.js terpisah |
| Keputusan mutu | Threshold ad-hoc | **Rule engine terdokumentasi** (severity × coverage × confidence) dengan skor 0–100 |
| Explainability | Hanya confidence | **Rantai penalaran**: rule apa yang terpicu + bukti angka |
| Dashboard | Hanya inspeksi tunggal | **5 view**: inspeksi, batch, laporan, analitik, kontrol |
| Dataset | Publik / lama | **Dataset baru** dengan audit κ |
| Deployment | `python app.py` | **Docker Compose**, API portabel (ONNX) |
| Laporan | HTML per gambar | **PDF A4 audit-ready** per periode + CSV |

---

## 7. Pembagian Kerja

### Wafiq — Dataset & Anotasi (Minggu 1–2)
- Defect taxonomy 12 kelas
- Anotasi manual di Label Studio
- Audit κ, split dataset, `data.yaml`
- **Blocker utama Rifan** → harus selesai pertama

### Rifan — Model & API (Minggu 2–4)
- Training YOLOv8n, evaluasi mAP
- Modul keputusan (area → severity → verdict)
- FastAPI: `/predict`, `/batch`, `/ws`, `/health`
- Export ONNX + Docker

### Sukma — Dashboard & UI/UX (Minggu 3–5)
- Next.js: 5 halaman
- ExplainPanel (rantai penalaran)
- Chart analitik (trend, Pareto)
- Ekspor laporan PDF/CSV
- Integrasi end-to-end

### Semua (Minggu 5)
- Docker Compose, load test, dokumentasi, rehearsal demo

---

## 8. Alur Kerja Berurutan (Critical Path)

```
WEEK 1          WEEK 2          WEEK 3          WEEK 4          WEEK 5
│               │               │               │               │
├─ Wafiq:       ├─ Wafiq:       ├─ Rifan:       ├─ Rifan:       ├─ SEMUA:
│  taksonomi    │  anotasi 600  │  training     │  FastAPI      │  docker-compose
│  pilot 200    │  audit κ      │  tuning       │  ONNX, bench  │  load test
│               │  SPLIT ✅     │  decision.py  │               │  dokumen
├─ Rifan:       ├─ Rifan:       ├─ Sukma:       ├─ Sukma:       ├─ rehearsal
│  setup env    │  baseline     │  setup next   │  inspeksi      │  DEMO
│  pipeline     │  training     │  design token │  batch         │
│  pilot        │  (pilot data) │               │  analitik      │
│               │               │               │  laporan       │
└───────────────┴───────────────┴───────────────┴───────────────┘
        ▲               ▲               ▲
        │               │               │
    Wafiq mulai    dataset → Rifan   API → Sukma
```

**Handoff gates (harus lulus sebelum lanjut):**

| Gate | Dari | Ke | Syarat lulus |
|------|------|-----|--------------|
| G1 | Wafiq | Rifan | `data.yaml` valid, ≥ 800 gambar, split 80/10/10, audit κ ≥ 0.75 |
| G2 | Rifan | Sukma | `/predict` + `/health` live, schema JSON final, Swagger tersedia |
| G3 | Rifan + Sukma | Tim | Docker Compose up, E2E flow jalan (upload → verdict → laporan) |

**Aturan anti-blocking:** jika upstream telat, downstream kerja dengan **mock**:
- Rifan pakai pilot set (200 gambar) — tidak perlu tunggu 800
- Sukma pakai mock API (MSW/Prism) dengan schema yang sudah disepakati

---

## 9. Timeline Ringkas

| Minggu | Fokus Utama | Milestone |
|--------|-------------|-----------|
| 1 | Wafiq: taksonomi + pilot anotasi | Taksonomi v1, 200 gambar teranotasi |
| 2 | Wafiq: anotasi penuh + split · Rifan: baseline training | **Dataset siap** (G1), baseline model |
| 3 | Rifan: full training + decision module · Sukma: setup frontend | Model v1, skeleton dashboard |
| 4 | Rifan: API + ONNX · Sukma: halaman inti | **API stabil** (G2), dashboard fungsional |
| 5 | Integrasi, laporan, docker, rehearsal | **Sistem utuh** (G3), demo siap |

---

## 10. Deliverable Tim

| # | Deliverable | Lokasi | Pemilik |
|---|-------------|--------|---------|
| 1 | Dataset teranotasi + taksonomi | `data/annotated/`, `docs/defect_taxonomy.md` | Wafiq |
| 2 | Model YOLO + ONNX | `models/` | Rifan |
| 3 | Inference API | `src/backend/` | Rifan |
| 4 | Dashboard web | `src/frontend/` | Sukma |
| 5 | Kontrak data bersama | `src/shared/` | Tim |
| 6 | Docker Compose | `docker-compose.yml` | Tim |
| 7 | Dokumentasi arsitektur | `docs/architecture.md` | Tim |
| 8 | Laporan evaluasi model | `docs/model_evaluation.md` | Rifan |
| 9 | Panduan UI | `docs/ui_guide.md` | Sukma |
| 10 | Panduan anotasi + audit | `docs/annotation_guide.md` | Wafiq |

---

## 11. Metrik Keberhasilan Tim

| Kategori | Metrik | Target |
|----------|--------|--------|
| **Data** | Gambar teranotasi / Cohen's κ | ≥ 800 / ≥ 0.75 |
| **Model** | mAP50 / mAP50-95 | ≥ 0.75 / ≥ 0.50 |
| **Keputusan** | Verdict accuracy vs inspektur | ≥ 0.85 |
| **Performa** | Latency p95 (CPU) / throughput | < 200 ms / ≥ 10 img/s |
| **Produk** | Halaman dashboard fungsional | 5/5 |
| **Deployment** | `docker-compose up` tanpa error | 1 command |
| **Dokumentasi** | Semua deliverable terdokumentasi | 10/10 |

---

## 12. Risiko Tim & Mitigasi

| Risiko | Dampak | Mitigasi |
|--------|--------|----------|
| Dataset telat | Blokir Rifan & Sukma | Pilot set 200 gambar untuk validasi pipeline awal; mock API untuk Sukma |
| Kontrak API berubah | Integrasi rusak | Schema disepakati di minggu 1 (`src/shared/schemas.py`), versioning `/api/v1/` |
| Salah satu anggota sakit | Progress melambat | Dokumentasi + kode jelas; setiap orang paham alur tetangga |
| Scope creep | Tidak selesai | Kunci 5 halaman + 5 endpoint; fitur tambahan ke backlog |
| Model akurasi rendah | Verdict tidak dipercaya | Baseline YOLOv8s, augmentasi, tambah data; laporkan honestly di evaluasi |
| Waktu integrasi kurang | Demo gagal | Integrasi mulai minggu 4 (bukan minggu 5), 2 sesi rehearsal |

---

## 13. Dampak & Relevansi Industri

**Bagi industri:**
- Reduksi biaya inspeksi manual, konsistensi keputusan
- Data kualitas tersimpan → dasar perbaikan proses (SPC, Pareto)
- Audit-ready → memenuhi kebutuhan ISO 9001

**Bagi akademik:**
- Studi kasus integrasi CV + software engineering dalam satu sistem
- Dataset baru untuk domain injection molding
- Demonstrasi explainable decision-making (bukan black box)

**Pengembangan lanjutan:**
- SHAP pada model tabular tambahan (XGBoost/LightGBM) untuk prediksi risiko proses
- Grad-CAM untuk visual explainability
- Integrasi MES/PLC, multi-camera, edge deployment

---

## 14. Referensi

Lengkap + status verifikasi: lihat `proposals/referensi_terverifikasi.md` (sumber kebenaran).

**Model & deteksi cacat (DINOv2)**
- Oquab, M. et al. (2024). *DINOv2: Learning Robust Visual Features without Supervision*. arXiv:2304.07193. doi:10.48550/arXiv.2304.07193
- EL Ghadoui, M., Mouchtachi, A., & Majdoul, R. (2024). Smart defect detection using transfer learning in injection molding. *Int. J. Adv. Manuf. Technol.*, 133, 625–639. doi:10.1007/s00170-024-13768-5
- Zhou, Z.-W. et al. (2023). Prediction of Short-Shot Defects in Injection Molding by Transfer Learning. *Applied Sciences*, 13(23), 12868. doi:10.3390/app132312868
- Bovo, E. et al. (2026). Evaluation of different defect-inspection setups for injection molding parts. *Scientific Reports*, 16, 24057. doi:10.1038/s41598-026-52635-z
- Bhatt, P. M. et al. (2021). Image-Based Surface Defect Detection Using Deep Learning: A Review. *J. Comput. Inf. Sci. Eng.*, 21(4), 040801. doi:10.1115/1.4049535
- Redmon, J. et al. (2016). You Only Look Once. CVPR (baseline deteksi box — metode lama, dipertahankan pembanding)

**RAG & hybrid retrieval**
- Lewis, P. et al. (2021). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. arXiv:2005.11401.
- Cormack, G. V., Clarke, C. L. A., & Büttcher, S. (2009). Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods. *SIGIR '09*, 758–759. doi:10.1145/1571941.1572114

**Keputusan / klasik ML**
- Chen, T., & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. *ACM SIGKDD '16*, 785–794. doi:10.1145/2939672.2939785

**Standar & visualisasi**
- ISO 20457:2026 — *Plastics moulded parts — Tolerances and acceptance conditions* (ganti 2018 — sudah withdrawn)
- ISO 9001:2026 — *Quality management systems* (ganti 2015 — sudah withdrawn)
- Few, S. (2012). *Show Me the Numbers*. Analytics Press.
- Tufte, E. R. (2001). *The Visual Display of Quantitative Information*. Graphics Press.
- Cohen, J. (1960). A coefficient of agreement for nominal scales.
- Kazmer, D. (2007). *Injection Mold Design Engineering*. Hanser.
- FastAPI documentation
