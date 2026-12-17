# PROPOSAL 1 — Dataset Construction & Defect Taxonomy for Injection Molding Quality Control

> **USANG — jangan dipakai sebagai acuan (17 Des 2026).**
> Dokumen ini ditulis sebelum pivot metode ke DINOv2 + mesin aturan + RAG.
> Isinya masih menyebut YOLO sebagai metode dan 12 kelas sebagai taksonomi.
> Acuan yang berlaku: `docs/FAKTA_PROJECT.md`, `docs/defect_taxonomy.md`,
> dan `proposals/guide_captsone/PROPOSAL_PENELITIAN_..._rev3.docx`.
> Alasan: `docs/KOREKSI_YOLO_DAN_SCOPE_20261217.md`.

**Penanggung Jawab:** Wafiq
**Peran:** Dataset & Anotasi (Labeling Manual Cacat / Tidak Cacat)
**Durasi:** Minggu 1–2 (fondasi, jadi yang pertama mulai)

---

## 1. Latar Belakang

Model computer vision tidak akan lebih baik dari kualitas datasetnya. Pada domain manufaktur plastik (injection molding), cacat visual sangat bervariasi: ada yang jelas terlihat (short shot, flash), ada yang halus (flow mark, silver streak), dan ada yang bergantung sudut pandang/pencahayaan.

Tanpa taksonomi cacat yang jelas dan konsisten, anotasi antar-gambar akan saling bertentangan, dan model akan belajar "kebingungan" anotator, bukan cacat asli. Karena itu pekerjaan ini bukan sekadar "gambar kotak", tetapi **mendefinisikan bahasa kualitas** untuk seluruh tim dan untuk sistem.

---

## 2. Rumusan Masalah

1. Bagaimana membuat taksonomi cacat yang operasional (bisa dipakai anotator, inspektur, dan model)?
2. Bagaimana memastikan konsistensi anotasi ketika satu gambar dilihat dua orang?
3. Bagaimana menyiapkan dataset yang seimbang dan siap latih dalam waktu terbatas?

---

## 3. Tujuan

1. Menyusun **defect taxonomy** 2 level: kategori luas → kelas spesifik.
2. Membangun dataset anotasi baru (bukan dataset publik lama) dengan standar kualitas terukur.
3. Menyediakan split train/val/test yang reprodusibel + dokumentasi lengkap untuk Rifan (training) dan Sukma (label UI).

---

## 4. Ruang Lingkup

**In scope:**
- Klasifikasi visual cacat produk plastik hasil injection molding
- Anotasi bounding box (lokasi) + label kelas
- Audit kualitas anotasi (inter-annotator agreement)
- Dokumentasi taksonomi + contoh gambar per kelas

**Out of scope:**
- Cacat internal (non-visual, mis. void di dalam produk — butuh X-ray/ultrasonik)
- Cacat dimensi presisi (butuh metrologi)
- Anotasi segmentasi piksel (fase 2, jika waktu memungkinkan)

---

## 5. Taksonomi Cacat (Draft — divalidasi dengan literatur & praktisi)

### Level 1 — Kategori
| Kode | Kategori | Deskripsi |
|------|----------|-----------|
| D | Dimensional / Shape | Bentuk tidak sesuai desain |
| S | Surface | Permukaan tidak mulus/seragam |
| M | Material | Material tidak terdistribusi/tercampur benar |
| C | Contamination | Benda asing |

### Level 2 — Kelas Cacat
| Kode | Kelas | Kategori | Ciri Visual | Severity Default |
|------|-------|----------|-------------|------------------|
| D1 | Short Shot | Dimensional | Bagian produk tidak terisi penuh | Kritis |
| D2 | Flash / Burr | Dimensional | Material berlebih di parting line | Mayor |
| D3 | Warpage | Dimensional | Produk melengkung/puntir | Mayor |
| S1 | Flow Mark | Surface | Garis aliran material di permukaan | Minor |
| S2 | Silver Streak | Surface | Garis perak/keperakan (kelembapan) | Minor |
| S3 | Sink Mark | Surface | Cekungan halus di area tebal | Minor |
| S4 | Weld Line | Surface | Garis sambung aliran material | Minor |
| S5 | Scratch / Scuff | Surface | Goresan mekanis | Minor |
| M1 | Burn Mark | Material | Titik/area hitam terbakar | Kritis |
| M2 | Color Deviation | Material | Warna tidak sesuai standar | Mayor |
| C1 | Black Spot / Darkspot | Contamination | Bintik gelap benda asing | Mayor |
| C2 | Foreign Particle | Contamination | Partikel asing terlihat | Kritis |

> **Catatan:** tabel ini hidup di `docs/defect_taxonomy.md` dan dipakai bersama oleh model (label), API (severity), dan dashboard (warna/ikon).

---

## 6. Metodologi

### 6.1 Pengumpulan Data
- Sumber: foto produk reject dari lini produksi / sampel laboratorium / koleksi mitra industri
- Target minimum: **800–1.200 gambar** (cukup untuk YOLOv8n fine-tune)
- Variasi wajib: sudut, pencahayaan (terang/redup), background, kamera
- Format: JPG/PNG, resolusi ≥ 640×640

### 6.2 Tooling — Label Studio (Docker)
```bash
docker run -it -p 8080:8080 -v $(pwd)/data:/label-studio/data \
  heartexlabs/label-studio:latest
```
- Template: Object Detection with Bounding Boxes
- Label config: 12 kelas dari taksonomi di atas
- Multi-user: Wafiq (anotator utama) + 1 reviewer untuk audit

### 6.3 Protokol Anotasi
1. **Pre-annotation** dengan model lama (jika ada) → anotator hanya koreksi (hemat waktu 40–60%)
2. **Anotasi penuh** manual untuk 10% sampel sebagai "golden set"
3. **Review pass**: 100% gambar di-review minimal sekali
4. **Aturan batas kotak**: bounding box tight, tidak boleh memotong cacat, tidak boleh melebar > 10% area cacat

### 6.4 Audit Kualitas Anotasi
- **Double annotation** pada 10% sampel → hitung **Cohen's κ** per kelas
- Target: κ ≥ 0.75 (substantial agreement)
- Jika κ < 0.6 pada kelas tertentu → definisi kelas diperjelas / gambar di-drop

### 6.5 Split Dataset
| Split | Proporsi | Jumlah (dari 1.000) |
|-------|----------|---------------------|
| Train | 80% | 800 |
| Val | 10% | 100 |
| Test | 10% | 100 |

- **Stratified** per kelas (agar kelas minor tetap terwakili di val/test)
- Seed tetap: `42`
- Split dilakukan **setelah** semua anotasi selesai (bukan per batch) untuk hindari leakage

### 6.6 Augmentasi (diserahkan ke Rifan, tapi didefinisikan di sini)
- Horizontal flip, rotasi ±10°, brightness/contrast ±20%, blur ringan
- **Tidak boleh**: vertical flip (orientasi produk bermakna), crop agresif (bisa hilangkan cacat kecil)

---

## 7. Deliverable

| # | Deliverable | Lokasi | Kriteria Selesai |
|---|-------------|--------|------------------|
| 1 | Taksonomi cacat final | `docs/defect_taxonomy.md` | 12 kelas, ada contoh gambar tiap kelas |
| 2 | Dataset mentah | `data/raw/` | ≥ 800 gambar, metadata sumber |
| 3 | Dataset teranotasi (YOLO) | `data/annotated/` | images+labels, split 80/10/10 |
| 4 | `data.yaml` | `src/ml/data.yaml` | Path, nc, names valid |
| 5 | Laporan audit anotasi | `docs/annotation_audit.md` | Cohen's κ per kelas, distribusi kelas |
| 6 | Panduan anotasi | `docs/annotation_guide.md` | Bisa dipakai anotator baru tanpa training |
| 7 | Dataset card | `docs/dataset_card.md` | Sumber, lisensi, bias, limitasi |

---

## 8. Timeline

| Minggu | Aktivitas | Output |
|--------|-----------|--------|
| 1 (hari 1–3) | Studi literatur cacat injection molding, susun draft taksonomi | `defect_taxonomy.md` v0.1 |
| 1 (hari 4–7) | Setup Label Studio, upload 200 gambar pertama, anotasi pilot | Pilot set + revisi taksonomi v0.2 |
| 2 (hari 1–4) | Anotasi batch besar (600 gambar), pre-annotation | Dataset 80% selesai |
| 2 (hari 5–6) | Double annotation 10%, hitung κ, review pass | `annotation_audit.md` |
| 2 (hari 7) | Split train/val/test, tulis `data.yaml`, serah ke Rifan | **Dataset siap latih** ✅ |

---

## 9. Risiko & Mitigasi

| Risiko | Dampak | Mitigasi |
|--------|--------|----------|
| Kelas tidak seimbang (short shot jarang) | Model bias ke kelas mayor | Stratified split + class weight (Rifan) + augmentasi |
| Anotasi tidak konsisten | mAP rendah meski data banyak | Golden set + κ audit + panduan anotasi |
| Gambar kurang variatif | Model overfit ke 1 kondisi | Wajibkan variasi pencahayaan/background |
| Waktu anotasi melebihi estimasi | Blokir Rifan | Pre-annotation dengan model lama + mulai dari 800 gambar minimum |
| Dataset sensitif (milik mitra) | Tidak bisa dipublikasi | Dataset card dengan lisensi jelas, anonymize metadata |

---

## 10. Metrik Keberhasilan

1. **Kuantitas:** ≥ 800 gambar teranotasi, ≥ 12 kelas terwakili
2. **Kualitas:** Cohen's κ ≥ 0.75 (substantial)
3. **Kelengkapan:** 100% gambar punya label, 0 file orphan
4. **Konsistensi:** `data.yaml` valid, split reprodusibel dengan seed
5. **Dokumentasi:** Anotator baru bisa lanjut kerja hanya dengan membaca panduan

---

## 11. Kontribusi terhadap Sistem Keseluruhan

Dataset ini adalah **input tunggal** untuk dua pekerjaan lain:
- Rifan butuh `data/annotated/` + `data.yaml` untuk training → **blocker utama**
- Sukma butuh daftar kelas + severity untuk render warna/ikon/legend di UI → **kontrak data**

Karena itu pekerjaan ini **harus selesai lebih dulu** dan **harus stabil** (perubahan label setelah training = retrain).

---

## 12. Referensi

Status verifikasi: lihat `proposals/referensi_terverifikasi.md`.

- ISO 20457:2026 — *Plastics moulded parts — Tolerances and acceptance conditions* (edisi 2018 sudah withdrawn, ganti 2026) — dasar OK vs cacat
- Kazmer, D. (2007). *Injection Mold Design Engineering*. Hanser.
- EL Ghadoui, M. et al. (2024). Smart defect detection using transfer learning in injection molding. *Int. J. Adv. Manuf. Technol.*, 133, 625–639. doi:10.1007/s00170-024-13768-5 — augmentasi di dataset kecil
- Zhou, Z.-W. et al. (2023). Prediction of Short-Shot Defects in Injection Molding by Transfer Learning. *Applied Sciences*, 13(23), 12868. doi:10.3390/app132312868 — kelas short_shot
- Ha, H., & Jeong, J. (2021). CNN-Based Defect Inspection for Injection Molding Using Edge Computing and Industrial IoT Systems. *Applied Sciences*, 11(14), 6378. doi:10.3390/app11146378 — akuisisi citra & augmentasi
- Bhatt, P. M. et al. (2021). Image-Based Surface Defect Detection Using Deep Learning: A Review. *J. Comput. Inf. Sci. Eng.*, 21(4), 040801. doi:10.1115/1.4049535 — taksonomi cacat
- Cohen, J. (1960). A coefficient of agreement for nominal scales — inter-annotator agreement
- Label Studio Documentation — antarmuka anotasi
