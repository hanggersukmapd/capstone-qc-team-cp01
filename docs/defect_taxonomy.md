# Defect Taxonomy — Kontrak Data Bersama

Dipakai oleh: **Wafiq** (label anotasi), **Rifan** (severity + verdict), **Sukma** (warna/ikon UI).
Perubahan tabel ini = perubahan kontrak → harus disepakati ketiga orang.

## Kategori (Level 1)

| Kode | Kategori |
|------|----------|
| D | Dimensional / Shape |
| S | Surface |
| M | Material |
| C | Contamination |

## Kelas (Level 2) — 12 kelas

| ID | Kode | `names` di data.yaml | Kategori | Ciri visual | Severity | Warna UI |
|----|------|----------------------|----------|-------------|----------|----------|
| 0 | D1 | `short_shot` | Dimensional | Bagian produk tidak terisi penuh | kritis | `#da1e28` |
| 1 | D2 | `flash` | Dimensional | Material berlebih di parting line | mayor | `#f1c21b` |
| 2 | D3 | `warpage` | Dimensional | Produk melengkung / puntir | mayor | `#f1c21b` |
| 3 | S1 | `flow_mark` | Surface | Garis aliran material | minor | `#0f62fe` |
| 4 | S2 | `silver_streak` | Surface | Garis keperakan (kelembapan) | minor | `#0f62fe` |
| 5 | S3 | `sink_mark` | Surface | Cekungan halus di area tebal | minor | `#0f62fe` |
| 6 | S4 | `weld_line` | Surface | Garis sambung aliran | minor | `#0f62fe` |
| 7 | S5 | `scratch` | Surface | Goresan mekanis | minor | `#0f62fe` |
| 8 | M1 | `burn_mark` | Material | Area hitam terbakar | kritis | `#da1e28` |
| 9 | M2 | `color_deviation` | Material | Warna tidak sesuai standar | mayor | `#f1c21b` |
| 10 | C1 | `darkspot` | Contamination | Bintik gelap benda asing | mayor | `#f1c21b` |
| 11 | C2 | `foreign_particle` | Contamination | Partikel asing | kritis | `#da1e28` |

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
2. ada severity `kritis` → **REJECT**
3. coverage ≥ 2.0% → **REJECT**
4. ada severity `mayor` → **REVIEW**
5. sisanya (minor saja) → **ACCEPT**

Pemetaan ke brief dosen:

| Brief | Internal | Aksi operator |
|-------|----------|---------------|
| diterima | ACCEPT (OK) | lanjut packing |
| diperiksa ulang | REVIEW | inspektur cek manual |
| ditolak | REJECT (NG) | rework / scrap |
