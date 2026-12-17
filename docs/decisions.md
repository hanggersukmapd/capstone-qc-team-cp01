# Decision Log — Capstone QC (Sukma)

> **STATUS ANGKA (17 Des 2026).** Isi log di bawah ini adalah catatan
> historis sesi 29 Nov 2026 (scope 2 part, 5 kelas, 2.234 citra).
> **Scope final penelitian sekarang: 1 part `PART UPPR-CVR LWR-CVR`,
> 4 kelas cacat + OK, 920 citra (555 NG + 365 OK).** Rujukan angka
> yang berlaku: `docs/FAKTA_PROJECT.md`, `docs/defect_taxonomy.md`,
> dan `tools/audit/check_facts.py`. Alasan penyempitan: lihat
> `docs/KOREKSI_YOLO_DAN_SCOPE_20261217.md` dan
> `docs/SESI_20261217_scope_1part.md`.

**Sumber:** Sesi pemetaan kebutuhan 29 Nov 2026. Berisi 7 pertanyaan kunci
(yang diajukan sebelum mulai kerja) + jawaban final yang disepakati.
Dipakai untuk narasi Bab I–III & supaya tidak bolak-balik tanya.

## Konteks 7 pertanyaan

Sebelum menulis kode, diajukan 7 pertanyaan pemetaan (sesi
`20261129_211453_8cd98d`). Pertanyaan disesuaikan setelah diklarifikasi
bahwa **Rifan pegang model**, jadi fokus ke domain Sukma (data + UI/UX + narasi).

---

## Q1 — Dataset asli: kondisi & jumlah per kelas

**Pertanyaan:** Total gambar per kelas cacat + berapa OK? File di `data/raw/`
atau masih di `RAW_IMAGE_PARTS` gitignored?

**Jawaban final (diverifikasi):**
- Data asli masih di `RAW_IMAGE_PARTS/` (887M, gitignored), belum di `data/raw/`.
- 2 part: `GRILLE ROOM VENT ASSY`, `UPPR-CVR LWR-CVR`.
- 5 kelas cacat + 1 OK = **2.234 gambar total**.

| Kelas | Jumlah |
|-------|--------|
| short_shot | 266 |
| silver_streak | 260 |
| minus_collar | 235 |
| flash | 161 |
| filter_media_over | 67 |
| OK | 1.245 |

**Keputusan:** Data tetap di lokasi asli (gitignored), proses EDA/bersih/split
memakai salinan — tidak mengubah folder sumber.

---

## Q2 — Format data: klasifikasi atau bounding box?

**Pertanyaan:** Data per-folder (klasifikasi) atau sudah ada anotasi YOLO .txt?

**Jawaban final:** **Klasifikasi image-level** (folder = label). Belum ada
bounding box anotasi.

**Keputusan:** Pipeline "deteksi box" pada proposal **tidak bisa langsung
dipenuhi dari dataset ini** tanpa anotasi. Revisi Bab III harus mencerminkan
bahwa pendekatan = **klasifikasi OK/NG per gambar** (bukan lokalisasi box).
Tugas Sukma selanjutnya: bersihkan folder, deteksi duplikat/junk, split
train/val/test, EDA, dokumentasi.

---

## Q3 — Narasi Bab I–III: berapa kelas?

**Pertanyaan:** Sinkron ke 4 kelas final (short_shot, flash, silver_streak,
filter_media_over) atau tetap sebut 12?

**Jawaban final:** **5 kelas multi-class + 1 OK.** minus_collar ditambahkan
sebagai kelas ke-5 (lihat Q4). Judul/tema sistem tetap
"Explainable Quality Control & Smart Manufacturing Dashboard".

**Keputusan:** Proposal & Bab I–III direvisi dari "12 kelas" → "5 kelas + OK".
Kontrak disinkron (lihat `docs/CHANGELOG.md`).

---

## Q4 — MINUS COLLAR (235 img): buang atau kelas?

**Pertanyaan:** MINUS COLLAR cuma ada di part UPPR-CVR. Buang (jadi 4 kelas)
atau jadi kelas ke-5?

**Pertimbangan yang ditimbang:**
- Buang = kehilangan 235 gambar (24% dari 989 NG).
- Lipat ke `short_shot` = data aman tapi short_shot jadi 2 gejala.
- Kelas sendiri = data aman + bisa dievaluasi terpisah, tapi kelas timpang.

**Jawaban final:** **Tetap kelas ke-5 (`minus_collar`, D5, kritis).** Supaya
235 gambar tidak hilang dan bisa dievaluasi per-gejala di Bab IV.

**Catatan klarifikasi:** Sempat tertukar — "silver yang dialihkan". Diklarifikasi:
- `GRILLE/NG - SILVER` = **260 gambar nyata** (bukan kosong) = `silver_streak`, kelas sah.
- `UPPR-CVR/NG - SILVER` = **0 file** (folder kosong) — ini yang "tidak ada isinya".
- Yang jadi kelas ke-5 = `minus_collar`, bukan silver.

---

## Q5 — Stack UI/UX

**Pertanyaan:** Tetap Next.js 14+TS+Tailwind, atau bebas? Ada Figma? Target
prototype statis atau siap integrasi API?

**Jawaban final:** **Bebas memilih stack.** Tidak pakai Next.js — dibuat
**HTML/CSS/JS statis** di `src/frontend-uiux/` (kiosk, touch-first, kamera live
via getUserMedia). Tidak ada Figma; acuan visual = gambar Gemini + brief.
Target: **prototype fungsional** yang siap ganti `simulate()` dengan
WebSocket ke FastAPI Rifan (`/ws/predict`).

**File:** `index.html`, `styles.css`, `app.js`, `contract.js`, `README.md`.

---

## Q6 — Fitur UI paling krusial (demo)

**Pertanyaan:** Dari inspeksi/batch/laporan/analitik/admin — pilih 3 prioritas
untuk demo 16 hari.

**Jawaban final (diimplementasikan):**
1. **Inspeksi kamera live** — panel kamera, overlay bounding box, chip verdict
   PASS/REVIEW/NG, jam berjalan.
2. **Modal KETERANGAN** (tombol `i`) — detail deteksi: daftar cacat, severity,
   area%, confidence, action.
3. **Statistik real-time** — total inspeksi, OK, NG, kartu LAST NG (flash).

Backlog (belum dibangun): batch, laporan PDF, analitik tren/Pareto, halaman admin.

---

## Q7 — Bab I–III: bagian yang bermasalah

**Pertanyaan:** Draf di repo atau luar? Bagian mana yang salah (dataset dummy,
12 kelas, metrik, arsitektur Gradio)?

**Jawaban final:**
- Draf Bab I–III **di luar repo** (Google Docs/Word terpisah); di repo hanya ada
  `TB1_Capstone_...docx` di `proposals/guide_captsone/`.
- Yang perlu direvisi di narasi:
  - **Dataset dummy → data asli** `RAW_IMAGE_PARTS/` (2.234 gambar).
  - **12 kelas → 5 kelas + OK.**
  - **Arsitektur Gradio monolit → kiosk HTML/JS + FastAPI (Rifan).**
  - **Target metrik** disesuaikan: karena klasifikasi (bukan deteksi box),
    metrik jadi accuracy/precision/recall/F1 per kelas (bukan mAP).
  - Perlu ditambah: penjelasan data asli, workflow 5 kelas, pembagian tim 3 org.

---

## Keputusan yang dikunci (supersede draft proposal)

| # | Area | Keputusan final |
|---|------|-----------------|
| D1 | Kelas | 5 kelas cacat + 1 OK |
| D2 | Format | Klasifikasi image-level (bukan deteksi box) |
| D3 | Stack UI | HTML/CSS/JS statis (bukan Next.js) |
| D4 | minus_collar | Kelas ke-5 (tidak dibuang) |
| D5 | Metrik | Klasifikasi: acc/precision/recall/F1 (bukan mAP) |
| D6 | Data mentah | Tetap di `RAW_IMAGE_PARTS` gitignored; proses pakai salinan |

## Perubahan status

- [x] Q1 dataset & jumlah — final
- [x] Q2 format klasifikasi — final
- [x] Q3 narasi 5+1 kelas — final
- [x] Q4 minus_collar kelas ke-5 — final
- [x] Q5 stack HTML/CSS/JS — final
- [x] Q6 3 fitur prioritas — final (diimplementasi)
- [x] Q7 revisi Bab I–III — final

---

## D7 — Checkpoint UNet scratch 10-shot (Rifan) ditahan

**Tanggal:** 5 Des 2026 · **Bukti:** `docs/audit_unet_scratch_10shot.md`

Audit langsung isi `unet_scratch_10shot_s42.pt`: 118 tensor, `StandardUNet(4)`,
31.037.828 param, cocok `strict=True`. Tapi forward pass → **100% Background**
di 48 citra asli + 6 input sintetis. Tidak pernah keluar satu piksel cacat.

Skor mIoU 0.8812 di notebook berasal dari `compute_image_metrics` yang memberi
IoU = **1.0** untuk kelas absen (bukan di-skip). Prediksi kosong pun dapat 0.7445.

Keputusan:
- Checkpoint **tidak dipakai** sebagai baseline dashboard, tidak dikutip sebagai performa.
- Adapter `mask → box → verdict` **ditunda** sampai checkpoint sehat tersedia.
- Temuan masuk **Bab IV bagian keterbatasan** (bukan disembunyikan).
- Rifan diminta kirim ulang: checkpoint dengan metadata training + sel evaluasi
  yang menyimpan `pred_class`, `pred_conf`, `pred_area_pct` per citra.

Catatan: pemilik sah audit ini = Rifan (model), Sukma hanya mengaudit untuk
memastikan data yang masuk dashboard valid.

---

## D8 — DINOv2 semi 10-shot dipasang sebagai model utama, tapi checkpoint ditahan

**Tanggal:** 6 Des 2026 · **Bukti:** `docs/audit_dinov2_semi_10shot.md`

`dinov2_semi_10shot_s42.pt` (126 MB) diterima. Struktur: DINOv2 ViT-S/14 + decoder
U-Net kustom, 291 tensor, 4 kelas (`Background`, `Short_Mold`, `Flash`, `Minus_Collar`).
Arsitektur direkonstruksi di `src/ml/dinov2_seg.py` dan lolos `strict=True` 0/0.

Hasil forward: **sama seperti UNet — 100% Background** di semua input (48 citra
asli + 6 sintetis + 5 resolusi). Uji 24 varian wiring decoder tak ada yang
memisahkan NG dari OK. Fitur decoder punya variansi spasial, `seg_head` datar →
training/head kolaps, bukan wiring atau backbone.

Keputusan:
- DINOv2 dipasang sebagai **model utama** `/api/detect` (bukan 501 lagi):
  `src/ml/infer.py` (mask → box → payload) + `src/backend/app/main.py`.
- Tapi karena checkpoint degenerate, endpoint sementara selalu `boxes=[]` → ACCEPT.
  **Jangan didemokan ke dosen tanpa menyebut status checkpoint.**
- Nol ubah UI: begitu checkpoint sehat menggantikan file `.pt`, output langsung nyata.
- Kelas `silver_streak` + `filter_media_over` belum bisa keluar (head cuma 4 kelas).
  Gap ini masuk keterbatasan Bab IV, bersama temuan UNet.
- Rifan diminta: checkpoint dengan metadata training + pseudo-label stats.
- Catatan: model inference butuh `torch` + `opencv-python`; venv proyek saat ini
  belum punya `torch` (lewat python global). `requirements-rag.txt` sudah ditambah.
