# Fakta Project — Satu Sumber Kebenaran untuk Semua Dokumen

Semua laporan, proposal, slide, dan PPT mengambil angka dari file ini.
Kalau ada dokumen yang angkanya beda dengan file ini, dokumennya yang salah.
Sumber mesin: `src/shared/constants.py`, `src/ml/data.yaml`, `docs/defect_taxonomy.md`.

Cek otomatis: `python tools/audit/check_facts.py`

---

## 1. Identitas

| Item | Nilai |
|------|-------|
| Mahasiswa | Hangger Sukma Prima Darsono |
| NIM | 41522010226 |
| Program Studi | Teknik Informatika, Fakultas Ilmu Komputer, Universitas Mercu Buana |
| Judul | Sistem Inspeksi Visual Otomatis Berbasis DINOv2 dan Retrieval-Augmented Generation untuk Klasifikasi Cacat Produk Injection Molding |
| Tim | Sukma (data + antarmuka + aturan keputusan), Wafiq (dataset dari kantor), Rifan (model computer vision) |
| Dosen Pembimbing | Dr. Hadi Santoso, S.Kom., M.Kom. |

## 2. Dataset

Scope rev4 (17 Des 2026): **1 part, 4 kelas cacat + OK, 920 citra.**

| Item | Nilai |
|------|-------|
| Total citra | 920 |
| NG (cacat) | 555 |
| OK | 365 |
| Rasio NG:OK | 1,52 : 1 |
| Jumlah part | 1 |
| Part | UPPR-CVR LWR-CVR |
| Asal data | Arsip produksi kantor Wafiq (plastic injection molding manual) |

Sebaran per kelas (4 cacat + OK):

| Kode | Kelas | Kategori | Severity | Jumlah |
|------|-------|----------|----------|--------|
| D1 | `short_shot` | Dimensional | kritis | 92 |
| D2 | `flash` | Dimensional | mayor | 161 |
| D3 | `filter_media_over` | Dimensional | mayor | 67 |
| D4 | `minus_collar` | Dimensional | kritis | 235 |
| — | OK | — | none | 365 |

Cek aritmetika: 92 + 161 + 67 + 235 = 555. 555 + 365 = 920.
Split latih/validasi/uji: 736 / 92 / 92.

Catatan yang WAJIB ditulis di dokumen, bukan disembunyikan:
- Label data bersifat **image-level (klasifikasi)**, bukan bounding box. Tidak ada metrik mAP/IoU kotak.
- Scope dipersempit 17 Des 2026: part GRILLE ROOM VENT ASSY (1.314 citra) dikeluarkan dari
  dataset penelitian dan tetap disimpan di disk sebagai arsip. `silver_streak` ikut keluar
  karena hanya ada di GRILLE (dan folder `NG - SILVER` di UPPR-CVR kosong, 0 file).
- Kelas tersepi `filter_media_over` (67 citra) — laporkan recall kelas ini terpisah.
- Kelas `minor` tidak terpakai (bobot 2,0 tetap ada di kontrak, tanpa kelas pemakai).
- Checkpoint `models/dinov2_semi_10shot_s42.pt` hanya 3 kelas (`short_shot`, `flash`,
  `minus_collar`) — tidak mengenal `filter_media_over`, dan statusnya masih kolaps.

## 3. Aturan Keputusan (mesin aturan)

| Parameter | Nilai |
|-----------|-------|
| Bobot severity kritis / mayor / minor / none / unknown | 12,0 / 6,0 / 2,0 / 0,0 / 3,0 |
| `COVERAGE_NG_PCT` | 2,0 % |
| `COVERAGE_PENALTY_FACTOR` | 4,0 |
| `COVERAGE_PENALTY_CAP` | 30 |
| Skor maksimum kritis | 49 |
| Skor maksimum mayor / luas | 69 |
| Skor maksimum minor | 89 |
| Skor OK | 100 |

Urutan verdict (berhenti di yang pertama cocok):
1. Tidak ada cacat → ACCEPT
2. Ada severity kritis → REJECT
3. Coverage ≥ 2,0 % → REJECT
4. Ada severity mayor → REVIEW
5. Sisanya (minor saja) → ACCEPT

Pemetaan ke istilah dosen: ACCEPT = diterima, REVIEW = diperiksa ulang, REJECT = ditolak.

## 4. Status Model — ANGKA INI BELUM BOLEH MASUK LAPORAN

Audit 5–6 Des 2026 (`docs/audit_unet_scratch_10shot.md`, `docs/audit_dinov2_semi_10shot.md`):

- `unet_scratch_10shot_s42.pt` memprediksi 100 % Background pada 48 citra asli + 6 sintetis.
- `dinov2_semi_10shot_s42.pt` juga kolaps ke Background.
- Skor mIoU 0,8812 di notebook berasal dari bug metrik: kelas absen diberi IoU = 1,0.
- 24 varian wiring diuji, tidak ada yang diskriminatif.

Konsekuensi: **belum ada satu pun metrik performa model yang sah untuk dilaporkan.**
Semua tempat di dokumen yang butuh accuracy/precision/recall/F1 ditandai `[PERLU DATA RIFAN]`.
Jangan mengisi dengan angka dari notebook sampai bug metrik diperbaiki dan checkpoint sehat masuk.

## 5. Aturan Penulisan Dokumen

- Bahasa Indonesia formal (KBBI). Istilah asing dimiringkan: *dataset*, *deep learning*, *computer vision*, *bounding box*, *real-time*, *short shot*, *sink mark*, *flash*.
- Sitasi APA edisi ketujuh, wajib lewat reference manager (Mendeley/Zotero) sesuai arahan Kaprodi.
- Angka selalu disertai sumber: "tercatat di `docs/defect_taxonomy.md`".
- Setiap angka baru harus ditambahkan ke file ini dulu, baru dipakai di dokumen.
