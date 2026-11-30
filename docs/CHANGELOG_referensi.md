# Changelog — Referensi Proposal Disinkronkan ke Sistem Aktual

**Tanggal:** 30 Nov 2026
**Pemicu:** Proposal draft memakai referensi untuk sistem yang **sudah tidak dibangun**
(YOLOv8 deteksi box, dataset Kaggle, Gradio). Sistem final: DINOv2 + klasifikasi +
rule engine + RAG/hybrid search + FastAPI + kiosk UI. Referensi yang salah sistem =
ditolak reviewer sebanyak DOI salah.

## Yang berubah

| # | File | Sebelum | Sesudah |
|---|------|---------|---------|
| 1 | `proposals/referensi_terverifikasi.md` | **tidak ada** | master baru: 14 referensi, per-entry status ✅/⚠️ |
| 2 | `proposals/team_unified.md` §14 | 7 baris (ISO 2015/2018, Ultralytics YOLOv8) | 4 kelompok topik (model/RAG/ML/standar) + DOI |
| 3 | `proposals/rifan_cv_api.md` §11 | 5 baris (YOLOv8, ONNX, ISO 2018) | Model DINOv2 + RAG + RRF + XGBoost + ISO 2026 |
| 4 | `proposals/wafiq_dataset.md` §12 | 5 baris (Ultralytics, Label Studio, ISO 2018) | ISO 2026 + 4 paper cacat injeksi + Cohen + Label Studio |
| 5 | `proposals/sukma_dashboard.md` §15 | 6 baris (Next.js, shadcn, ISO 2015) | ISO 9001:2026 + ISO 20457:2026 + Few + Tufte + RAG/RRF |

## Temuan penting (perlu keputusan dosen)

### 1. Dua standar ISO sudah WITHDRAWN
| Standar di proposal lama | Status | Pengganti |
|---|---|---|
| ISO 9001:2015 | ❌ withdrawn | **ISO 9001:2026** (terbit 16 Sep 2026, transisi 3 th) |
| ISO 20457:2018 | ❌ withdrawn (6 Agu 2026) | **ISO 20457:2026** |

Mengutip edisi lama = kesalahan faktual. Sudah diganti ke edisi 2026 di semua file.

### 2. Model utama berubah dari YOLO → DINOv2
- Proposal lama: YOLOv8n + YOLO11m, deteksi bounding box, mAP.
- Sistem nyata: **DINOv2** (self-supervised ViT) + **klasifikasi** (acc/prec/rec/F1),
  bukan deteksi box. YOLO hanya disisakan sebagai **baseline pembanding** (Redmon 2016).

### 3. Tambahan referensi untuk komponen yang tidak ada di proposal lama
- **RAG** (Lewis 2021) + **RRF** (Cormack 2009) — pipeline hybrid search + LLM lokal.
- **XGBoost** (Chen & Guestrin 2016) — komponen keputusan/analitik.
- **Bovo 2026** (Sci Rep) + **Zhou 2023** (short-shot) — bukti kelas cacat nyata.

## Cara verifikasi (lengkap per-entry di `referensi_terverifikasi.md`)

Tiap referensi dibuka langsung dari halaman sumber; hanya field yang **terlihat**
yang dicatat (jurnal, vol, halaman, DOI). Sumber yang kena botwall
(MDPI 1999-4893/16/2/95, IEEE 10.1109/ubmk59864.2023.10286748) **tidak dikutip**
karena tak terverifikasi — diganti paper terbuka yang setara.

## Uji / hasil
- 4 seksi Referensi proposal sudah sinkron ke master.
- Tidak ada angka dataset diubah di sini (angka tetap dari `docs/CHANGELOG.md`
  taksonomi 5+1: 989 NG + 1245 OK = 2.234 img).

## Backlog
- [ ] Cek halaman+DOI Redmon YOLO (CVPR 2016) langsung di IEEE — masih `[BELUM DICEK]`.
- [ ] Konfirmasi ke dosen: pakai ISO 2026 atau tetap boleh sitasi edisi lama sbg histori.
