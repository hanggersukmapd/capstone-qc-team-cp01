# Changelog — Taksonomi 12 → 5 Kelas + 1 OK

**Tanggal:** 29 Nov 2026
**Pemicu:** Dataset asli (`RAW_IMAGE_PARTS/`) terbukti hanya memuat 5 jenis cacat
(plus OK), bukan 12 kelas taksonomi umum yang tertulis di proposal draft.
Kontrak data lama (12 kelas) tidak cocok dengan data nyata → sinkron ke 5+1.
Keputusan: disepakati Sukma + Rifan + Wafiq (lihat `docs/decisions.md`).

## Ringkasan

| Aspek | Sebelum (12 kelas) | Sesudah (5+1 kelas) |
|-------|--------------------|---------------------|
| Jumlah kelas cacat | 12 | **5** |
| Kelas OK (negative) | tidak ada | **1** (`OK`) |
| Total label | 12 | **6** |
| Dasar taksonomi | umum injection molding | **data produksi asli** |
| Sumber label | asumsi proposal | folder `RAW_IMAGE_PARTS/PARTS/` |

## Kelas: sebelum → sesudah

**Diangkat (masuk 5 kelas final):**

| Kelas | ID/kode | Severity | Jumlah (final) | Asal folder |
|-------|---------|----------|----------------|-------------|
| `short_shot` | 0 / D1 | kritis | 266 | SHORT MOLD (GRILLE 174 + UPPR-CVR 92) |
| `flash` | 1 / D2 | mayor | 161 | FLASHES (UPPR-CVR 161) |
| `silver_streak` | 2 / D3 | minor | 260 | SILVER (GRILLE 260) |
| `filter_media_over` | 3 / D4 | mayor | 67 | FILTER MEDIA OVER (UPPR-CVR 67) |
| `minus_collar` | 4 / D5 | kritis | 235 | MINUS COLLAR (UPPR-CVR 235) |
| `OK` | - | none | 1.245 | OK (GRILLE 880 + UPPR-CVR 365) |

**Dicabut (tidak ada di data asli):**
`warpage`, `flow_mark`, `sink_mark`, `weld_line`, `scratch`,
`burn_mark`, `color_deviation`, `darkspot`, `foreign_particle`.

> Catatan: 7 kelas dicabut itu masih punya file placeholder di
> `data/knowledge/*.md` (backlog, tidak aktif — `CLASS_META` hanya memuat 5).
> File lama tidak dihapus agar bisa dipulihkan jika taksonomi direvisi lagi.

## Total data (diverifikasi dari `RAW_IMAGE_PARTS/`)

- **Cacat (NG):** 989 gambar (5 kelas)
- **OK (good):** 1.245 gambar
- **Grand total:** 2.234 gambar
- **Rasio NG:OK:** 0.79 : 1

Per part:
| Part | short_shot | flash | silver_streak | filter_media_over | minus_collar | OK |
|------|-----------|-------|---------------|-------------------|--------------|-----|
| GRILLE ROOM VENT ASSY | 174 | 0 | 260 | 0 | 0 | 880 |
| UPPR-CVR LWR-CVR | 92 | 161 | 0 | 67 | 235 | 365 |

## File yang diubah

| File | Perubahan |
|------|-----------|
| `src/shared/constants.py` | `CLASS_NAMES` 12→5; `CLASS_INFO` di-trim + tambah `filter_media_over`/`minus_collar`; self-check `assert len==12`→`==5`, skenario test pakai kelas baru |
| `src/ml/data.yaml` | `nc: 12`→`nc: 5`; `names` di-rename + di-reorder (index 0-4) |
| `src/rag/kb.py` | `CLASS_META` 12→5; self-check `96`→`len(CLASS_META)*8` (40) |
| `docs/defect_taxonomy.md` | Tabel 12→5+OK, tambah kolom jumlah + part asal; aturan verdict merujuk kelas nyata |
| `src/frontend-uiux/contract.js` | `DEFECT_CLASSES` + `CLASS_SEVERITY` 12→5 |
| `src/frontend-uiux/app.js` | `SIM_CLASSES` 12→5 |
| `tests/test_rag.py` | `burn_mark`→`minus_collar`, `scratch`→`silver_streak`; hitungan chunks dinamis |

## File yang ditambahkan

| File | Isi |
|------|-----|
| `data/knowledge/filter_media_over.md` | placeholder KB kelas baru (format 8 seksi, masih `TODO`) |
| `data/knowledge/minus_collar.md` | placeholder KB kelas baru (format 8 seksi, masih `TODO`) |
| `docs/CHANGELOG.md` | file ini |
| `docs/decisions.md` | log 7 pertanyaan pemetaan + jawaban final |

## Alur dampak

Sinkron taksonomi ini mengubah **kontrak data bersama**. Dampak berantai:

```
docs/defect_taxonomy.md  (sumber kebenaran)
   ├─ src/shared/constants.py   → decide() + severity per kelas (Rifan)
   ├─ src/rag/kb.py             → knowledge base per kelas (RAG)
   ├─ src/ml/data.yaml          → class id YOLO (Rifan training)
   └─ src/frontend-uiux/contract.js → warna/ikon/label UI (Sukma)
```

Semua titik ini HARUS konsisten. Uji lulus:
- `python src/shared/constants.py` → semua assert lulus
- `python src/rag/kb.py` → parser OK, 40 chunks (5×8)
- `python tests/test_rag.py` → semua assert lulus, 44 chunks total

## Keputusan yang TIDAK diambil (backlog)

- `MINUS COLLAR` (235) sempat dipertimbangkan untuk **dibuang** (skema 4 kelas)
  atau **dilipat ke short_shot**. Diputuskan tetap **kelas ke-5** agar 235 gambar
  tidak hilang dan bisa dievaluasi terpisah di Bab IV.
- 7 md kelas lama belum dihapus (backlog).
- Placeholder `filter_media_over` + `minus_collar` belum diisi konten nyata.
