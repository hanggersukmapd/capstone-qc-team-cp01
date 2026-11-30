# Defect Taxonomy — Kontrak Data Bersama

Dipakai oleh: **Wafiq** (label anotasi), **Rifan** (severity + verdict), **Sukma** (warna/ikon UI).
Perubahan tabel ini = perubahan kontrak → harus disepakati ketiga orang.

## Klasifikasi per-gambar (image-level, bukan deteksi box)

Data produksi di-label **per folder** (klasifikasi gambar), bukan bounding box.
Kelas `OK` = produk tidak cacat (negative class untuk keputusan QC).

> **FINAL 29 Nov 2026 — 5 kelas cacat + 1 kelas OK (6 label).**
> Dataset asli `RAW_IMAGE_PARTS/`: 2 part (GRILLE ROOM VENT ASSY, UPPR-CVR LWR-CVR),
> total **2.234 gambar** = **989 NG** + **1.245 OK**.
> Revisi dari draft 12 kelas (taksonomi umum injection molding) ke 5 kelas
> yang benar-benar ada di data produksi.

## Kelas — 5 cacat + 1 OK

| ID | Kode | `names` di data.yaml | Kategori | Ciri visual (data) | Severity | Warna UI | Jumlah | Part asal |
|----|------|----------------------|----------|--------------------|----------|----------|--------|-----------|
| 0 | D1 | `short_shot` | Dimensional | Produk tidak terisi penuh (SHORT MOLD) | kritis | `#da1e28` | 266 | GRILLE 174 + UPPR-CVR 92 |
| 1 | D2 | `flash` | Dimensional | Material berlebih di parting line (FLASHES) | mayor | `#f1c21b` | 161 | UPPR-CVR 161 |
| 2 | D3 | `silver_streak` | Surface | Garis keperakan/kelembapan (SILVER) | minor | `#0f62fe` | 260 | GRILLE 260 |
| 3 | D4 | `filter_media_over` | Dimensional | Filter media menonjol/berlebih (FILTER MEDIA OVER) | mayor | `#f1c21b` | 67 | UPPR-CVR 67 |
| 4 | D5 | `minus_collar` | Dimensional | Bagian collar kurang material (MINUS COLLAR) | kritis | `#da1e28` | 235 | UPPR-CVR 235 |
| - | OK | `OK` (negative) | - | Produk tidak cacat (OK/good) | none | `#2e7d32` | 1.245 | GRILLE 880 + UPPR-CVR 365 |

**Total: 989 cacat + 1.245 OK = 2.234 gambar.** Rasio NG:OK = 0.79 : 1.

Catatan:
- Kelas timpang antar part: `silver_streak` hanya GRILLE, `flash`/`filter_media_over`/`minus_collar` hanya UPPR-CVR. Model harus belajar asosiasi kelas-part.
- Kelas paling sepi: `filter_media_over` (67) — perlu augmentasi / careful eval (recall kelas jarang).
- Folder kosong: `PART UPPR-CVR LWR-CVR/NG - SILVER` (0 file) — diabaikan.

## Aturan Keputusan (dipakai Rifan, ditampilkan Sukma)

Bobot penalti severity:

| Severity | Bobot |
|----------|-------|
| kritis | 12.0 |
| mayor | 6.0 |
| minor | 2.0 |
| none | 0.0 |
| unknown | 3.0 |

Ambang:

| Parameter | Nilai | Arti |
|-----------|-------|------|
| `COVERAGE_NG_PCT` | 2.0 | Coverage cacat ≥ 2% → REJECT walau semua minor |
| `COVERAGE_PENALTY_FACTOR` | 4.0 | Pengali coverage → penalti skor |
| `COVERAGE_PENALTY_CAP` | 30 | Batas atas penalti coverage |
| `SCORE_CAP[kritis]` | 49 | Skor maksimum saat REJECT kritis |
| `SCORE_CAP[mayor/luas]` | 69 | Skor maksimum saat REJECT mayor/luas |
| `SCORE_CAP[minor]` | 89 | Skor maksimum saat REVIEW minor |

Prioritas verdict (berurutan, berhenti di yang pertama cocok):

1. tidak ada box → **ACCEPT**
2. ada severity `kritis` (short_shot, minus_collar) → **REJECT**
3. coverage ≥ 2.0% → **REJECT**
4. ada severity `mayor` (flash, filter_media_over) → **REVIEW**
5. sisanya (minor saja: silver_streak) → **ACCEPT**

Pemetaan ke brief dosen:

| Brief | Internal | Aksi operator |
|-------|----------|---------------|
| diterima | ACCEPT (OK) | lanjut packing |
| diperiksa ulang | REVIEW | inspektur cek manual |
| ditolak | REJECT (NG) | rework / scrap |
