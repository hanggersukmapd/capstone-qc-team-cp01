# Changelog

## 2026-12-13 — Jalur demo memakai model yang benar-benar ada

Latar: user minta "demo menggunakan model-model yang ada, dari 0 sampai
dashboard". Saat dijalankan, checkpoint yang ada tidak bisa dipakai apa adanya.
Tiga masalah ditemukan dan diperbaiki/dilaporkan:

1. **`/api/health` melaporkan `model_state: "ready"` untuk model rusak.**
   Klien (UI, skrip) bisa menyimpulkan "model siap pakai". Sekarang ada
   `ready_degenerate` + `model_error`, ditentukan oleh
   `is_known_degenerate()` yang benar-benar menjalankan model pada dua citra
   ekstrem (hitam & putih); kalau argmax keduanya Background → head kolaps.
   Tidak menebak dari nama berkas.
2. **`is_known_degenerate` membuat `/api/health` menggantung** (satu forward
   pass per request). Ditambahkan `functools.lru_cache(maxsize=8)` →
   health 14 ms. Tanpa cache, halaman kiosk tidak pernah selesai memuat
   banner status.
3. **UI tidak pernah menampilkan status model.** Penguji tidak akan tahu
   modelnya buta. Ditambahkan `#modelWarn` (banner merah) yang hanya muncul
   saat `model_state` bukan `ready`, dengan teks yang menyebut verdict di layar
   **tidak** mencerminkan kondisi part.

Bukti terukur (`tools/scan_batch.py --mode model --n 40`):

- 40 foto (20 NG + 20 OK), 308,7 detik (7,7 detik/foto di CPU)
- Box cacat dihasilkan model: **0**
- Verdict: **ACCEPT 40**, REVIEW 0, REJECT 0
- Recall (NG tertangkap): **0,0%** · Akurasi 50,0% (tebakan konstan)

Sebagai pembanding jalur label asli (`--mode gt --n 60`): recall 80%,
precision 100%, 30 box — membuktikan pipeline, rule engine, dan pencatatan
benar; yang rusak hanya checkpoint.

Berkas baru: `DEMO_MODEL.bat`, `docs/DEMO_DARI_NOL_KE_DASHBOARD.md`,
`tools/scan_batch.py`.
Berkas diubah: `app/server.py` (health jujur), `app/model/predictor.py`
(`is_known_degenerate` + cache), `app/frontend/{index.html,app.js,styles.css}`
(banner status model).

## 2026-12-13 — Dashboard & ekspor: output yang bisa diperiksa setelah scanning

Latar: user bertanya "dashboard interaktifnya output-nya ke mana?". Ditemukan
tiga masalah nyata saat diperiksa:

1. `/dashboard` balas **404** — `app.mount("/", StaticFiles(...))` didaftarkan
   sebelum route `@app.get("/dashboard")`, sehingga mount menelan semua path.
   `app/frontend/dashboard.html` memang belum ada.
2. Angka sidebar kiosk (TOTAL/OK/NG/LAST NG) pakai counter **in-memory**
   (`state = { total: 0 ... }`), bukan SQLite → hilang tiap refresh, beda antar
   tab. Nilai awal di HTML bahkan hardcode `1.284 / 1.241 / 43 / 14:31:02`.
3. Tidak ada jalur ekspor: angka tidak bisa dibawa keluar aplikasi.

Perbaikan:

| Berkas | Perubahan |
|--------|-----------|
| `app/server.py` | `mount("/")` dipindah ke **paling akhir**; `/dashboard` → `FileResponse(dashboard.html)`; `/api/export.csv` (header Indonesia, BOM UTF-8, CRLF); `/api/dashboard` terima `?source=` |
| `app/frontend/dashboard.html` | **baru** — KPI (total/NG/OK/NG rate/hari ini), riwayat 20 terakhir dengan kolom sumber, bar jenis cacat, filter hari + sumber, tombol ekspor CSV, banner peringatan sumber data |
| `app/store.py` | `export_rows()`; `summary(days, source)` — filter `model` menyaring keluar `gt_demo`/`mock`/`upload`; tambah `by_source`, `filter_source`, `avg_infer_ms` |
| `app/frontend/index.html` | angka default `0`, tidak lagi `1.284`; tombol **DASHBOARD** di header |
| `app/frontend/app.js` | `syncStatsFromDb()` baca `/api/dashboard` → sidebar kiosk ikut SQLite; dipanggil saat init dan setelah setiap deteksi GT |
| `app/frontend/styles.css` | `.btn-dash` |

Bukti yang diuji (bukan klaim): `/dashboard` 200 `text/html`; seed 4 inspeksi →
`/api/dashboard` total 4 OK 2 NG 2; filter `source=model` → total 0 (data demo
tersaring); CSV 5 baris, BOM + `attachment; filename="riwayat_inspeksi.csv"`;
kiosk tampil 4/2/2 dan tetap 4 setelah refresh; inspeksi dari kiosk → 5/NG 3,
dashboard ikut 5 baris. DB direset ke 0 setelah uji.

## 2026-12-12 — Mode demo replay ground truth (`GT_MODE`)

Latar: checkpoint `models/dinov2_semi_10shot_s42.pt` masih degenerate (selalu
prediksi Background, `boxes=[]`, hanya 3 dari 5 kelas) — lihat
`docs/audit_dinov2_semi_10shot.md`. Demo QC tidak bisa memakai model, tapi
butuh sesuatu yang bisa dipertanggungjawabkan.

Keputusan: demo memakai **label QC asli** dari nama folder dataset
(`RAW_IMAGE_PARTS/PARTS/`), verdict tetap dihitung rule engine `decide()` yang
sama. Tidak ada angka karangan, dan payload menyatakan dirinya `ground_truth`.

| Berkas | Perubahan |
|--------|-----------|
| `app/gt_index.py` | **baru** — index 2.234 label dari nama folder; `FOLDER_TO_CLASS` (5 cacat + OK) |
| `app/model/predictor.py` | param `gt`, env `GT_MODE`, `_gt_load()`, `gt_lookup()`, `predict_gt()`, `_gt_box()`, `_GT_AREA_PCT`; `_payload()` dapat `source`/`extra`; `warmup()` skip model saat GT; `predict_bgr`/`predict_bytes` raise di GT (cegah diam-diam pakai model) |
| `app/server.py` | `GT_MODE`; endpoint `/api/gt/samples`, `/api/gt/image/{filename}`, `/api/gt/detect`; `/api/health` lapor `gt_mode`, `mode`, `model_state: not_used_ground_truth`; store `source="gt_demo"` |
| `app/frontend/index.html` + `styles.css` + `app.js` | panel **MODE DEMO** (pilih kelas → pilih gambar → verdict); confidence tampil `-` bukan `100%`; kolom conf cacat tampil "label asli"; bbox kosong saat PASS, bbox hijau untuk minor yang lolos |
| `docs/DEMO_GT_MODE.md` | **baru** — panduan demo + batasan + tabel hasil 6 kelas |

Hasil terverifikasi: short_shot REJECT 49, minus_collar REJECT 49, flash REVIEW 69,
filter_media_over REVIEW 69, silver_streak ACCEPT 89, OK ACCEPT 100.
Regresi: mode mock tetap REJECT/2 box/`source=model`; self-check predictor lolos.

Batas kejujuran yang dijaga: `source="ground_truth"`, `mock=false`,
`confidence_display=null`, `area_source="estimasi_tampilan"` (dataset hanya
label tingkat gambar, bukan bounding box).

---

## 2026-12-07 — Perbaikan pola laporan Bab 1-5

| Berkas | Perubahan |
|--------|-----------|
| `docs/laporan/build_structure.py` | `_force_black_text()` (54 run paragraf -> hitam `000000`; kecuali `HALAMAN JUDUL` putih + header tabel). `_add_page_number_footer()` + `_ensure_footer_refs()` (footer field PAGE per section, `footerReference` eksplisit di `sectPr`) |
| `docs/laporan/build_uts_gaps.py` | `make_table()` kembalikan spacer; heading 3.7 ditancapkan setelah tabel (caption + tabel tak lagi dipisah heading). Metrik "Konsistensi angka" -> "Keberhasilan tugas" (sinkron paragraf 3.6) |
| `LAPORAN_CAPSTONE_BAB1-5_Sukma_20261206.docx` | Rebuild: teks seragam hitam, nomor halaman per section, urutan Tabel 3.3 benar |

Akar masalah warna: warisan template UMB (42 run Normal + 30 run Caption warna `808080`), bukan generator.

---

# Changelog Lama — Taksonomi 12 - 5 Kelas + 1 OK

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

## 2026-12-15 — Daftar pustaka diverifikasi ke sumber primer + APA 7

24 entri daftar pustaka dicek satu per satu ke Crossref (`api.crossref.org/works/<DOI>`),
arXiv API, OpenAlex, OpenReview, openlibrary.org, dan metadata halaman penerbit
(`citation_*`). Bukti mentah: `docs/laporan/_crossref_refs.json`.
Skrip: `docs/laporan/fix_references.py` (idempoten, jalankan ulang dari backup).

### Entri yang faktanya salah → diperbaiki

| Sebelum | Sesudah | Dasar |
|---|---|---|
| Han dkk. (2024) | Liang dkk. (2025), Sensors 25(21) 6504 | `10.3390/s24216504` 404; DOI benar `10.3390/s25216504` |
| Hu dkk. (2022) JIM | Hu dkk. (2022) Sustainability 14(21) 14280 | `10.3390/su142114280` |
| Yang dkk. (2024) | Li dkk. (2024), Appl. Sci. 14(17) 7913 | Crossref: penulis Li, Wu, Shao |
| Somtochukwu dkk. (2024) | Thurston (2024), JCSSA 4(5) 1–7 | penulis tunggal; metadata `citation_author` |
| Yuliyanto dkk. (2024) | Yuliyanto dkk. (2022), JURITEK 2(3) 184–190 | `10.51903/juritek.v2i3.364` |
| Zhang dkk. article 31201 | article 30864 | `10.1038/s41598-024-81430-x` |
| Bovo dkk. 15(1) | 16(1) Article 24057 | `10.1038/s41598-026-52635-z` |
| Cormack … Buttcher | Buettcher | `10.1145/1571941.1572114` |
| Oquab dkk. arXiv 2023 | TMLR 2024 | OpenReview `Accepted by TMLR` |
| Lewis dkk. 2021 | 2020 (NeurIPS 33) | arXiv `2005.11401` published 2020-05-22 |
| Krevera Research (2024) | (n.d.) + tanggal akses | halaman tak bertanggal |

### Format

- Semua 24 entri: hanging indent 1,27 cm, Times New Roman 12 pt, nama jurnal +
  volume italic, urut abjad (APA 7).
- Tabel 2.1: `et al.` → `dkk.` (10 baris), nama/tahun disinkronkan dengan entri baru.
- Sitasi dalam teks disinkronkan: `Lewis dkk., 2021` → `2020`,
  `YOLO.` → `YOLO (Redmon dkk., 2016).`

### Verifikasi

- 0 sisa nama salah (`Somtochukwu`, `Han dkk`, `Yang dkk`, `et al`, `Buttcher`) di body.
- 0 sisa `Somtochukwu`/`et al` di seluruh tabel.
- Struktur dokumen tidak berubah: 302 paragraf · 8 tabel · 11 gambar.
- Backup: `%TEMP%/PROPOSAL_CAPSTONE_Sukma_20261214.bak.docx`.
