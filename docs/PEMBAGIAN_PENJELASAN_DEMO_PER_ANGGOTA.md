# Pembagian Penjelasan Demo per Anggota

Tujuan file ini: saat demo, tiga orang bisa menjelaskan **bagiannya sendiri**
tanpa saling memotong dan tanpa mengklaim hal yang bukan miliknya.

Jawaban singkat untuk pertanyaan "apakah tiap individu bisa menjelaskan
komposisi web-nya?" -> **Bisa, kalau tiap orang pegang 3 hal:** bagian mana
yang dia bangun, bagaimana bagian itu nyambung ke bagian lain, dan batas
jujurnya. Ketiga hal itu ada di bawah.

Rujukan teknis lengkap: `docs/PANDUAN_DEMO_APLIKASI_WEB.md`
Sumber angka: `docs/FAKTA_PROJECT.md`

---

## 0. PEMBAGIAN TANGGUNG JAWAB (SATU BARIS PER ORANG)

| Anggota | Domain | Yang dia pegang di aplikasi web |
|---|---|---|
| **Wafiq** | Dataset & taksonomi | Isi data yang membuat web punya arti: label, kelas, jumlah, batas validitas |
| **Rifan** | Model computer vision | Bagian yang mengubah gambar jadi daftar cacat + confidence + luas |
| **Sukma** | Data pipeline, antarmuka, aturan keputusan, narasi | Halaman web, aturan verdict, penyimpanan hasil, dashboard, dokumen |

Aturan main saat demo:
- Yang menjelaskan **lapisan**, bukan "aplikasinya". Tiap orang punya lapisan.
- Jangan mengklaim akurasi model kalau bukan bagianmu.
- Kalau ditanya hal di luar bagianmu, lempar ke orangnya. Itu bukan kelemahan,
  itu tanda tim paham batas.

---

## 1. WAFIQ — Dataset & Taksonomi Cacat

### Perannya
Menyediakan data dan **bahasa kualitas**: apa yang disebut cacat, bagaimana
membedakan kelas, berapa banyak sampelnya.

### Yang dia kerjakan (bisa disebut dengan angka)
- Data berasal dari arsip produksi (plastic injection molding manual), 1 part:
  `UPPR-CVR LWR-CVR` (scope rev4, 17 Des 2026).
- Total **920 citra**: **555 NG** + **365 OK** (rasio 1,52 : 1).
- Sebaran per kelas: `short_shot` 92 · `flash` 161 · `filter_media_over` 67 ·
  `minus_collar` 235.
- Menyusun taksonomi jadi 4 kelas cacat + 1 OK, lengkap dengan kategori
  (Dimensional) dan severity (kritis/mayor). Severity inilah yang
  nanti dipakai menghitung skor di web.
- Folder data dipertahankan di lokasi asli (`RAW_IMAGE_PARTS/`), proses bersih
  dan split memakai salinan — sumber tidak diubah.

### Bagian web yang harus dia jelaskan
Bukan kode, tapi **asal-usul isi**:
1. Nama kelas di web (`short_shot`, `flash`, dst.) berasal dari taksonomi ini.
2. Angka di dashboard (jenis cacat terbanyak, sebaran) berakar dari sebaran
   dataset ini.
3. Bobot severity yang dipakai rule engine diturunkan dari label severity ini.

### Kalimat siap pakai
"Kelas dan severity di aplikasi bukan karangan programmer. Itu hasil taksonomi
dataset: 920 citra, 555 NG di 4 kelas, 365 OK. Jadi saat web menulis
'REJECT karena cacat kritis', kata 'kritis' itu sudah didefinisikan di data,
bukan diputuskan di UI."

### Batas yang harus dia akui (jangan disembunyikan)
- Label bersifat **image-level (klasifikasi)**, **bukan bounding box**. Tidak
  ada metrik mAP/IoU. Ini alasan kotak di layar demo bersifat indikatif.
- Scope dipersempit ke 1 part: part GRILLE ROOM VENT ASSY (1.314 citra) dan
  kelas `silver_streak` keluar dari dataset penelitian (tetap ada di disk).
- `filter_media_over` paling sedikit (67 citra) — recall kelas ini harus
  dilaporkan terpisah, bukan ditelan akurasi global.

---

## 2. RIFAN — Model Computer Vision

### Perannya
Membangun model yang mengubah gambar produk menjadi daftar cacat: kelas,
lokasi, confidence, dan luas area.

### Yang dia kerjakan
- Arsitektur: **DINOv2-seg**, segmentasi semantik 4 kelas cacat + Background.
- Pendekatan **semi-supervised 10-shot**: backbone DINOv2 sudah terlatih
  self-supervised, fine-tune hanya dengan sedikit sampel berlabel per kelas.
- Checkpoint aktif: `models/dinov2_semi_10shot_s42.pt` (baru mengenal 3 kelas:
  short_shot, flash, minus_collar).
- Output mask diproses `mask_to_boxes` menjadi kotak relatif 0-1, supaya UI
  bisa menggambar di ukuran layar apa pun.
- Dua ukuran input: **224 px** untuk realtime (~0,8 s/frame di CPU 4 thread),
  **518 px** untuk upload (lebih akurat, ~5,1 s/frame).
- Menyediakan fungsi inferensi yang dipanggil server: `predict_bgr` (dari
  frame kamera) dan `predict_bytes` (dari file upload).

### Bagian web yang harus dia jelaskan
Lapisan model, dari sisi dalam ke layar:
1. Frame/gambar masuk -> resize -> normalisasi (mean/std) -> forward pass.
2. Keluaran softmax -> mask per piksel -> `mask_to_boxes` -> daftar
   `{class_name, confidence, area_pct, bbox}`.
3. Daftar itu **tidak** menentukan lolos/buang. Itu tugas aturan keputusan
   milik Sukma. Model hanya memberi bahan.
4. Payload yang sama dipakai jalur kamera (WebSocket) dan upload (REST).

### Kalimat siap pakai
"Model saya menjawab 'cacat apa, di mana, seberapa yakin, seluas apa'.
Model tidak menjawab 'part ini lolos atau dibuang'. Pemisahan itu disengaja:
keputusan buang/lolos harus bisa diperiksa manusia, bukan tersembunyi di
dalam model."

### Batas yang harus dia akui (WAJIB, ini titik paling rawan)
- Checkpoint saat ini **degenerate**: model selalu memprediksi Background,
  sehingga semua part jadi ACCEPT. Terdokumentasi di
  `docs/audit_dinov2_semi_10shot.md` dan `docs/audit_unet_scratch_10shot.md`.
- Karena itu demo memakai `GT_MODE=1` (label asli dataset), bukan prediksi
  model. Jangan pernah menyebut angka di layar demo sebagai akurasi model.
- Belum ada angka akurasi/mAP yang bisa diklaim. Yang ada dokumen audit,
  bukan klaim.
- Dataset tanpa bounding box, jadi evaluasi lokalisasi belum bisa dilakukan.

Cara jujur menyebutnya: "Adapter dan pipeline inferensi sudah benar dan sudah
diuji; yang belum sehat adalah bobot checkpoint-nya. Begitu checkpoint terlatih
dipasang, jalur kode yang sama langsung memakai prediksi asli tanpa ubah UI."

---

## 3. SUKMA — Antarmuka, Aturan Keputusan, Dashboard

### Perannya
Membangun bagian yang dilihat dan dipakai orang: halaman web, aturan keputusan,
penyimpanan hasil, dashboard, dan narasi/dokumen.

### Yang dia kerjakan (paling banyak menyentuh layar demo)
1. **Data pipeline**: bersihkan folder, deteksi duplikat/junk, split
   train/val/test, EDA.
2. **Kontrak data bersama** (`src/shared/constants.py`): daftar 4 kelas,
   kategori, severity, warna, dan **rule engine `decide()`**.
3. **Aplikasi web** (`app/`): server FastAPI, halaman kiosk, dashboard,
   WebSocket kamera, REST upload.
4. **Penyimpanan**: SQLite `app/data/qc.db` (tabel `detections`, `defects`)
   + ekspor CSV ber-BOM untuk Excel.
5. **Penanda kejujuran**: `GT_MODE`, `DEMO_MODE`, `source` pada tiap payload,
   status `model_state` di endpoint health, panel peringatan model di UI.
6. **Dokumen & narasi**: proposal, laporan, panduan demo.

### Bagian web yang harus dia jelaskan
Seluruh alur, karena dialah yang menyambung ketiganya:
1. **Halaman kiosk** (`/`): header + nama part, badge RUNNING, panel kamera
   dengan chip status, kartu TOTAL/OK/NG, kartu LAST NG TIME, tombol
   START/STOP/RESET/UPLOAD, panel MODE DEMO, footer (line, shift, koneksi, jam),
   dan modal KETERANGAN.
2. **Dua jalur pemeriksaan**: kamera live (WebSocket `/ws`, frame tiap ~300 ms,
   ada gerbang "tidak ada part -> skip inferensi") dan upload (`POST
   /api/detect`, sisi 518 px).
3. **Aturan keputusan** (`decide()`): skor `100 - Σ(bobot severity ×
   confidence) - min(coverage × 4, 30)`; bobot kritis 12, mayor 6, minor 2;
   urutan aturan: kritis -> REJECT, coverage ≥ 2% -> REJECT, mayor -> REVIEW,
   sisanya ACCEPT; batas skor REJECT ≤ 49, REVIEW ≤ 69, ACCEPT ≤ 89.
   Setiap hasil membawa `rules[]` yang tertulis di modal — inilah
   explainability-nya.
4. **Dashboard** (`/dashboard`): filter waktu 1/7/30/90 hari, filter sumber
   (semua / `gt_demo` / model asli), KPI, riwayat inspeksi, jenis cacat,
   ekspor CSV.
5. **Cara menjalankan**: `DEMO.bat` (server tanpa console, tunggu health, browser
   terbuka otomatis), `STOP_DEMO.bat` untuk mematikan.

### Kalimat siap pakai
"Model memberi bahan mentah: kotak, confidence, luas. Keputusan lolos/buang
dihitung aturan tertulis yang sama persis untuk semua jalur, dan alasannya
ditampilkan ke operator di modal KETERANGAN. Dashboard lalu merekap hasilnya,
dengan filter supaya data demo dan data model tidak pernah tercampur."

### Batas yang harus dia akui
- Belum ada autentikasi/login; CORS masih terbuka. Dirancang untuk jaringan
  lokal satu pabrik, bukan internet publik.
- Realtime di CPU ~0,8 s/frame, bukan 30 fps. Gerbang "ada part" dipakai supaya
  CPU tidak terbuang saat kamera kosong.
- Demo hari ini memperlihatkan **sistem**, bukan akurasi model.

---

## 4. URUTAN BICARA SAAT DEMO (TOTAL ±8 MENIT)

| Waktu | Siapa | Yang dibuka | Poin kunci |
|---|---|---|---|
| 0:00–1:00 | Sukma | Kiosk `/` | Apa yang dilihat: 2 halaman, 3 lapisan (tampilan, model, aturan) |
| 1:00–2:30 | Wafiq | Panel MODE DEMO | Asal data: 920 citra, 555 NG / 365 OK, 4 kelas, severity |
| 2:30–4:00 | Rifan | Panel MODE DEMO, pilih kelas NG | Model: DINOv2-seg, mask -> kotak, confidence, luas, 224 vs 518 px |
| 4:00–5:30 | Sukma | Modal KETERANGAN | Aturan skor, `rules[]`, kenapa REJECT / REVIEW / ACCEPT |
| 5:30–6:30 | Sukma + Rifan | Tombol UPLOAD | Jalur kedua: REST, payload sama, jalur kode sama |
| 6:30–7:30 | Sukma | `/dashboard` | Filter sumber `gt_demo` vs model asli, KPI, CSV |
| 7:30–8:00 | Semua | — | Satu kalimat penutup (bagian 5) |

Kalau waktu mepet: lewati UPLOAD dan CSV, jangan lewati modal KETERANGAN
(itu bukti explainability) dan jangan lewati pengakuan mode demo.

---

## 5. PENUTUP BERSAMA (SATU KALIMAT, DIUCAPKAN BERGANTIAN ATAU OLEH SATU ORANG)

"Aplikasi sudah lengkap ujung ke ujung: data berlabel, model, aturan keputusan
yang bisa dijelaskan, dashboard, dan ekspor. Bagian yang belum adalah akurasi
model, dan demo hari ini memakai label asli dataset — itu kami sampaikan
terbuka, bukan disembunyikan."

---

## 6. TIGA PERTANYAAN PENJEBak DAN SIAPA YANG MENJAWAB

| Pertanyaan | Penjawab | Inti jawaban |
|---|---|---|
| "Ini prediksi model atau label asli?" | Rifan + Sukma | Label asli dataset (`GT_MODE`, `source: ground_truth`). Checkpoint masih degenerate, terdokumentasi di `docs/audit_dinov2_semi_10shot.md` |
| "Kenapa part ini ditolak?" | Sukma | Tunjukkan `rules[]` di modal: severity kritis / coverage ≥ 2% / mayor. Skor dihitung dari bobot tertulis |
| "Berapa akurasi modelnya?" | Rifan | Belum bisa diklaim; checkpoint belum sehat. Yang ada dokumen audit, bukan angka klaim |

Kalau ada pertanyaan keempat di luar ketiga ini dan penjawabnya tidak yakin:
jawab "akan kami cek dan sampaikan", jangan mengarang angka.
