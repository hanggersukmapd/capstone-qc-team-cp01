# Defect Taxonomy — Kontrak Data Bersama

Dipakai oleh: **Wafiq** (label anotasi), **Rifan** (severity + verdict), **Sukma** (warna/ikon UI).
Perubahan tabel ini = perubahan kontrak → harus disepakati ketiga orang.

## Klasifikasi per-gambar (image-level, bukan deteksi box)

Data produksi di-label **per folder** (klasifikasi gambar), bukan bounding box.
Kelas `OK` = produk tidak cacat (negative class untuk keputusan QC).

> **FINAL 17 Des 2026 — 4 kelas cacat + 1 kelas OK (5 label), 1 part.**
> Scope penelitian dipersempit ke satu part: **UPPR-CVR LWR-CVR**,
> total **920 gambar** = **555 NG** + **365 OK**.
> Part GRILLE ROOM VENT ASSY (1.314 gambar) dikeluarkan dari dataset penelitian —
> foldernya tetap ada di disk sebagai arsip, tidak dihitung.
> `silver_streak` keluar dari taksonomi: hanya ada di GRILLE, dan folder
> `NG - SILVER` di UPPR-CVR kosong (0 file).

## Kelas — 4 cacat + 1 OK

| ID | Kode | `names` di data.yaml | Kategori | Ciri visual (data) | Severity | Warna UI | Jumlah |
|----|------|----------------------|----------|--------------------|----------|----------|--------|
| 0 | D1 | `short_shot` | Dimensional | Produk tidak terisi penuh (SHORT MOLD) | kritis | `#da1e28` | 92 |
| 1 | D2 | `flash` | Dimensional | Material berlebih di parting line (FLASHES) | mayor | `#f1c21b` | 161 |
| 2 | D3 | `filter_media_over` | Dimensional | Filter media menonjol/berlebih (FILTER MEDIA OVER) | mayor | `#f1c21b` | 67 |
| 3 | D4 | `minus_collar` | Dimensional | Bagian collar kurang material (MINUS COLLAR) | kritis | `#da1e28` | 235 |
| - | OK | `OK` (negative) | - | Produk tidak cacat (OK/good) | none | `#2e7d32` | 365 |

**Total: 555 cacat + 365 OK = 920 gambar.** Rasio NG:OK = 1,52 : 1.

Catatan:
- Semua kelas berasal dari satu part (UPPR-CVR LWR-CVR) — tidak ada lagi masalah kelas timpang antar part.
- Kelas paling sepi: `filter_media_over` (67) — perlu augmentasi / careful eval (recall kelas jarang).
- Folder kosong: `PART UPPR-CVR LWR-CVR/NG - SILVER` (0 file) — diabaikan.
- Kelas `minor` tidak terpakai (`silver_streak` keluar). Bobot 2,0 tetap ada di kontrak
  agar jalur "hanya minor → ACCEPT" tidak perlu dibongkar; tidak ada kelas yang memakainya.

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
5. sisanya → **ACCEPT**

Catatan: kelas `minor` tidak terpakai sejak `silver_streak` keluar taksonomi
(scope 1 part, 17 Des 2026). Bobot 2,0 tetap ada di kontrak.

Pemetaan ke brief dosen:

| Brief | Internal | Aksi operator |
|-------|----------|---------------|
| diterima | ACCEPT (OK) | lanjut packing |
| diperiksa ulang | REVIEW | inspektur cek manual |
| ditolak | REJECT (NG) | rework / scrap |
