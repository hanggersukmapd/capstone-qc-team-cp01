# CATATAN SESI 17 DES 2026 — Sempitkan scope ke 1 part / 4 kelas

Status: **DRAFT SUBMITTED** — proposal rev4 dibuat, belum dikirim.
File aktif: `proposals/guide_captsone/PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261217_rev4.docx`

---

## 1. Keputusan yang sudah diambil (jangan diubah tanpa alasan baru)

| Hal | Keputusan | Bukti / sumber |
|---|---|---|
| Part | **1 part saja: UPPR-CVR LWR-CVR** | user, 17 Des (dari usulan Wafiq via Rifan) |
| GRILLE ROOM VENT ASSY | **dibuang dari dataset penelitian**, tetap ada di disk sebagai arsip | user: "grille gausah diapa2in" |
| silver_streak | **keluar dari taksonomi** (5 kelas → 4) | user: "kita gapake silver"; folder NG - SILVER di UPPR-CVR kosong 0 berkas (memang kosong dari pabrik) |
| Kode kelas | **D1–D4 dirapatkan** (D5 minus_collar → D4) | pilihan user |
| Kapan revisi dikerjakan | **sekalian saat revisi Bu Dhanny turun**, lalu kirim ulang sekali | user, 17 Des |
| Wafiq | **tidak perlu ditanya lagi** soal angka/scope | semua sudah terjawab sendiri |

**Penyebab selisih angka dengan tim:** hitungan lama ikut memasukkan GRILLE (1.314) + silver (260). Itu yang "tidak perlu dihitung".

---

## 2. Angka referensi baru (SATU-SATUNYA yang benar sekarang)

| | Lama (rev3) | Baru (rev4) |
|---|---|---|
| Total | 2.234 | **920** |
| NG | 989 | **555** |
| OK | 1.245 | **365** |
| Part | 2 | **1** |
| Kelas cacat | 5 | **4** |
| Split latih/val/uji | 1.787 / 224 / 223 | **736 / 92 / 92** |

Rincian per kelas (UPPR-CVR):

| No | Kelas | Kode | Severity | Jumlah |
|---|---|---|---|---|
| 1 | short_shot | D1 | Kritis | 92 |
| 2 | flash | D2 | Mayor | 161 |
| 3 | filter_media_over | D3 | Mayor | 67 |
| 4 | minus_collar | D4 | Kritis | 235 |
| – | OK | – | – | 365 |
| | **Total** | | | **920** |

Cek: 92 + 161 + 67 + 235 = 555 NG; 555 + 365 = 920.
Kelas tersepi = filter_media_over 67 (12% dari NG), recall dilaporkan terpisah.

---

## 3. Yang sudah dikerjakan (file nyata)

### Proposal
- **`proposals/guide_captsone/PROPOSAL_PENELITIAN_..._20261217_rev4.docx`** — dibuat dari rev3.
  - 22 paragraf disunting: abstrak ID (P40) + EN (P44), P113, P115, P120, P131–134, P166, P167,
    P176, P177, P181, P183, P198, P209, P214, P229, P236, P256, P289, P293, P294, P295, P297
  - **Tabel 3.1**: kolom `Grille` dihapus (7→6 kolom, tblGrid ikut dirapikan),
    baris data jadi 4 + OK + Total, baris Total duplikat dihapus
  - **Tabel 3.2**: 736 / 92 / 92, total 920
  - **Tabel 6** baris 1: "Empat kelas cacat dan satu kelas OK"
  - **Tabel 3** (penelitian terdahulu) baris 4: "silver streak" dibuang dari daftar definisi
  - P214 & P229: "enam kelas" → "lima kelas (empat cacat dan OK)"
  - P293: "dihitung per part dan per folder kelas" → "dihitung per folder kelas"

### Tools (bisa dijalankan ulang)
- `tools/sempitkan_scope_rev4.py` — generator rev4 dari rev3 (idempotent: selalu copy rev3 → rev4)
- `tools/fix_rev4_lanjutan.py` — abstrak, P113/P115, hapus baris Total duplikat, rapikan tblGrid
- `tools/verify_rev4.py` — cek sisa angka/kelas lama (harus 0 atau dijelaskan)
- `tools/tmp_dump_abstrak.py`, `tools/tmp_dump2.py` — probe sementara, **boleh dihapus**

### Dokumen
- `docs/PERTANYAAN_UNTUK_WAFIQ_20261217.md` — 12 pertanyaan; **hanya 2 yang menyentuh proposal**,
  dan keduanya sudah terjawab → file ini praktis usang, boleh diarsipkan.
- `docs/KOREKSI_YOLO_DAN_SCOPE_20261217.md` — koreksi YOLO + aritmetika 1-part (masih valid untuk bagian YOLO).

---

## 4. Verifikasi yang sudah lewat

- Sisa angka lama (`2.234`, `989`, `1.245`, `1.787`, `1.314`, `266`, `260`, `D5`, `enam kelas`,
  `dua part`, `kelima kelas`) di dalam document.xml rev4 = **0** (dicek via zipfile + regex).
- `python tools/audit/check_facts.py` lolos (tapi sumbernya masih angka lama — lihat bagian 5).
- Tabel 3.1: 7 baris × 6 kolom, header `No | Kelas | Kode | Severity | UPPR-CVR | Jumlah`.

**Sisa penyebutan "silver"/"GRILLE" yang SENGAJA dipertahankan (2):**
- P134 — batasan no. 5: alasan silver tidak dipakai + folder NG - SILVER kosong
- P295 — tahap 3: penjelasan yang sama di Bab III

---

## 5. BELUM DIKERJAKAN — ini yang harus digarisbawahi

### A. Menunggu pihak lain (tidak bisa dikerjakan sekarang)
1. **Revisi Bu Dhanny** — belum turun. Begitu turun, sunting di **rev4**, jangan di rev3.
2. **ACC Bu Dhanny** (pengampu) & **Pak Hadi** (pembimbing) — halaman Persetujuan butuh 2 TTD.
3. **Kalimat permakluman scope** wajib ada saat kirim ulang:
   > "Saya juga mempersempit ruang lingkup dataset ke satu part (UPPR-CVR LWR-CVR), sehingga
   > total menjadi 920 citra dengan empat kelas cacat — silver streak dikeluarkan karena hanya
   > ada di part GRILLE. Mohon koreksi bila ada yang keliru."

### B. Kode & dokumen masih angka LAMA (tidak menghambat Sempro, tapi bikin mismatch saat demo)
- `src/shared/constants.py` — CLASS_NAMES masih 5 kelas / D1–D5
- `src/ml/data.yaml` — `nc: 5`, nama kelas masih ada silver_streak
- `data/knowledge/silver_streak.md` — masih ada
- `src/frontend-uiux/app.js` + `app/frontend/` — masih 5 kelas
- `docs/FAKTA_PROJECT.md`, `docs/defect_taxonomy.md`, `docs/PANDUAN_DEMO_APLIKASI_WEB.md`
- `docs/PANDUAN_DEMO_PER_ANGGOTA_20261217.docx` + `docs/spec_panduan_demo.json`
  (masih sebut 2.234 & 5 kelas; generator `tools/build_panduan_demo_docx.py`)
- `tools/audit/check_facts.py` — masih memvalidasi 989+1245=2234; **harus diubah** kalau angka
  kanonik pindah ke 920, kalau tidak audit akan "lolos" dengan angka yang salah
- checkpoint `models/dinov2_semi_10shot_s42.pt` — hanya 3 kelas (short_shot, flash, minus_collar),
  tidak punya filter_media_over; ini sudah begitu sebelum scope dipersempit

**Keputusan yang belum diambil:** apakah kode ikut dipersempit ke 920/4 kelas, atau dibiarkan
sampai setelah Sempro. Kalau dibiarkan, saat demo angka aplikasi (2.234) beda dengan proposal (920).

### C. Housekeeping
- `tools/tmp_dump_abstrak.py` dan `tools/tmp_dump2.py` — probe sementara, hapus kalau mau bersih.
- `docs/PERTANYAAN_UNTUK_WAFIQ_20261217.md` — sudah tidak relevan (2 pertanyaan sudah terjawab).
- `docs/KOREKSI_YOLO_DAN_SCOPE_20261217.md` — bagian aritmetika 1-part masih 5 kelas;
  perlu update kalau mau dipakai sebagai rujukan.
- `docs/PANDUAN_DEMO_..._20261217.docx` belum sinkron.

---

## 6. Hal lain yang tetap berlaku (jangan lupa)

- Proposal rev3/rev4 = **DINOv2, bukan YOLO**. YOLO hanya alternatif ditolak + penelitian terdahulu.
  Dokumen yang masih YOLO: `TB1_Capstone_*.docx`, `UTS_Capstone_*.docx`, `README.md`,
  `proposals/{rifan_cv_api,team_unified,wafiq_dataset}.md` — semua tulisan sebelum pivot.
- Halaman Pengesahan tidak perlu (boleh dihapus); **Halaman Persetujuan WAJIB**, 2 kolom TTD:
  Dr. Ir. Hadi Santoso, S.Kom., M.Kom. (NIDN 0225067701) & Dhanny Permatasari Putri, S.Kom., M.T.
  (NUPTK 4160757658).
- Turnitin tidak wajib untuk Sempro (TU Agung 09:11).
- Demo: `GT_MODE=1`, port 8012, verdict dari `decide()` di `src/shared/constants.py`;
  checkpoint degenerate → demo memakai label asli, bukan prediksi model.
- `src/rag/` ada tapi **belum tersambung** ke `app/`. Jangan diklaim aktif.
- Rencana setelah Sempro: revisi Penguji 1+2 → submit proposal + laporan capstone final ke ULT → TA.

---

## 7. Cara lanjut di sesi berikutnya

1. Cek ada file baru di `proposals/guide_captsone/` (mungkin revisi dari Bu Dhanny).
2. Kalau ada: sunting **rev4**; jalankan `tools/verify_rev4.py` sesudahnya.
3. Kalau belum ada: putuskan apakah mau sinkronkan kode/panduan ke 920/4 kelas (bagian 5B).
4. Jangan bongkar ulang keputusan scope di bagian 1 kecuali ada bukti baru.
