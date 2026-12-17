# Pre-check Similarity Proposal (16 Des 2026)

Dokumen: PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261215_final.docx

Metode: perbandingan kalimat (fuzzy >=0.85) terhadap dokumen milik sendiri + template kampus.


## Hasil

- Kalimat body (>=8 kata): 257
- Kalimat yang identik dengan draft sendiri: 138 (53.7%)
- Template kampus (boilerplate): 3 kalimat
- TB1 / UTS: 0 kalimat identik

## Per bab

- PERNYATAAN: 0/4 kalimat (0%)
- ABSTRAK: 3/8 kalimat (38%)
- ABSTRACT: 3/8 kalimat (38%)
- KATA PENGANTAR: 2/7 kalimat (29%)
- BAB I: 14/37 kalimat (38%)
- BAB II: 37/43 kalimat (86%)
- BAB III: 16/50 kalimat (32%)
- BAB IV: 41/92 kalimat (45%)

## Catatan

- Seluruh overlap berasal dari draft sendiri (LAPORAN 6 Des 2026 & LAPORAN TEMPLATE 13 Des 2026), bukan dari web.
- Tidak ada indikasi copy dari sumber eksternal pada 3 kalimat yang diuji acak via web search.
- Rekomendasi: minta dosen exclude file sendiri saat submit Turnitin, atau parafrase ulang Bab II (86% overlap).

---

# UPDATE 16 Des 2026 — setelah finalisasi (dokumen 20261216_final)

Dokumen: `PROPOSAL_PENELITIAN_..._20261216_final.docx` (40 halaman, 6.826 kata body, 8 tabel, 14 gambar).

## Perubahan yang dilakukan

| # | Perubahan | Efek |
|---|-----------|------|
| F1 | Duplikasi kata "antarmuka web antarmuka web" (4.1) dihapus | -1 frasa |
| F2 | Paragraf 3.2 yang mengulang siklus Prototype dua kali (paragraf 175+176) digabung | -26 kata, hilangkan duplikasi internal |
| F3 | Angka ABSTRACT diseragamkan ke gaya Indonesia: 2,234 → 2.234; 1,245 → 1.245 | konsisten dgn ABSTRAK & body |
| F4 | BAB II diparafrase (10 dari 17 paragraf) | 0% match vs laporan 13 Des (sebelumnya 86%) |
| F5 | Entri `KATA PENGANTAR vi` ditambahkan ke DAFTAR ISI (sebelumnya tidak tercantum) | TOC lengkap |

## Hasil pre-check ulang (ratio penuh, ambang 0.85)

| Pembanding | Sebelum | Sesudah |
|------------|---------|---------|
| LAPORAN TEMPLATE 13 Des | 53.7% (138/257) | **33.7% (84/249)** |
| TB1 | 0 | 0 |
| UTS | 0 | 0 |
| Template kampus | 3 kalimat | 1 kalimat |

Per bab vs LAPORAN 13 Des: BAB I 41% · BAB II **0%** · BAB III 35% · BAB IV 46% · FRONT/ABSTRAK 34%.

## Verifikasi TOC (Word COM)

Semua 32 entri TOC cocok dengan halaman aktual (selisih 0), kecuali "DAFTAR ISI" yang memang tidak mencantumkan dirinya sendiri (normal).

## Catatan

- Overlap 33.7% seluruhnya = self-overlap dengan draft laporan sendiri (LAPORAN 13 Des), bukan sumber eksternal.
- Kalau draf laporan belum pernah di-submit ke Turnitin, skor Turnitin kemungkinan < 10%.
- Sisa yang belum diparafrase: BAB I, III, IV, FRONT (33.7%). Aman secara angka, tapi bisa diturunkan lagi kalau perlu.

---

## UPDATE 16 Des 2026 — Parafrase Bab I/III/IV (rev2)

Sasaran: menurunkan sisa kemiripan terhadap draft sendiri (`LAPORAN_CAPSTONE_TEMPLATE2026-FULL_Sukma_20261213.docx`).
Metode: restrukturisasi kalimat (bukan tukar kata sinonim), angka & sitasi dipertahankan verbatim.

Paragraf yang ditulis ulang: 40, 114, 118-121, 123-127, 176, 177, 185, 190, 193, 198, 209, 213, 214, 221, 222,
229, 230, 232-234, 236, 237, 246, 250, 252, 257 (35 paragraf).

Hasil precheck (ambang `SequenceMatcher.ratio() >= 0.85`, body = paragraf sebelum DAFTAR PUSTAKA):

| Rentang | Sebelum | Sesudah (rev2) |
|---|---|---|
| Body total | 109/249 = 43.8% | **25/268 = 9.3%** |
| Kalimat non-boilerplate | ~70 | **7** |
| BAB II | 0% | 0% |

Sisa 25 kalimat match: 15 di antaranya boilerplate institusional (judul, pernyataan karya sendiri,
halaman persetujuan, kata pengantar, kata kunci, caption tabel/gambar) + 7 kalimat pendek yang masih
mirip struktur (>0.85) + 3 kalimat nomor/daftar.

Verifikasi dokumen rev2 (`PROPOSAL_PENELITIAN_..._20261216_rev2.docx`):

- 40 halaman, 7.481 kata (Word `ComputeStatistics`), 8 tabel, 14 gambar, zip OK
- angka kunci utuh: 2.234 / 989 / 1.245 / 266 / 260 / 235 / 161 / 67 / 90-94% / 92% / 94,4% / 90,2%
- TOC statis 32 entri: **0 selisih** halaman vs heading aktual (Word COM, section-aware Roman)
- Daftar Tabel & Daftar Gambar 15 entri: **0 selisih** vs caption aktual
- 26 entri Daftar Pustaka; 8 nama (Hu, Jocher, Kim, Liang, Shi, Thurston, Yuliyanto, Zhang) tersitasi via Tabel 2.1
- semua 10 Gambar (2.1, 3.1-3.3, 4.1-4.6) & 5 Tabel (2.1, 3.1, 3.2, 4.1, 4.2) dirujuk di body, tidak ada yatim
- tidak ada sisa `2,234` / `1,245` gaya Inggris; tidak ada kata ganda

**Berkas final baru: `PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261216_rev2.docx`**


---

## UPDATE 16 Des 2026 — rev3 (perbaikan halaman persetujuan) + status kirim ke dosen

Perubahan dari rev2 → rev3 (hanya tabel tanda tangan halaman 3):

- Lebar tabel diubah jadi selebar area teks (2 x 3969 dxa = 7937 = 5.51"), `tblLayout=fixed`
- `tblCellMar` kiri/kanan 28 dxa (1.4 pt) menggantikan default 5.4 pt
- Nama dosen: bold 12 pt -> regular 11.5 pt

Hasil (Word COM `ComputeStatistics(1)`): nama

- `Dr. Ir. Hadi Santoso, S.Kom., M.Kom.` -> 1 baris
- `Dhanny Permatasari Putri, S.Kom., M.T.` -> 1 baris

Verifikasi rev3: 40 halaman, 7.481 kata, 8 tabel, 14 gambar, zip OK, angka kunci utuh, halaman 3 tetap hal. 3,
KATA PENGANTAR tetap hal. 7.

**Status pengiriman:** rev3 sudah di-upload ke Google Drive kampus -> Google Docs dan link-nya dikirim
ke bu Dhanny Permatasari Putri via email (16 Des 2026) untuk permohonan ACC Halaman Persetujuan.

**Catatan ULT (Panduan_Sidang_ULT.pdf) untuk Seminar Proposal:**

- Berkas: Dokumen Proposal + Halaman Persetujuan Proposal
- Halaman Persetujuan butuh Validasi Dosen Pengampu (absensi) + ACC Dosen Pembimbing
- Syarat: bimbingan di ULT min. 5x, semua SUDAH DI CHECK, status BIMBINGAN SELESAI
- "Pernyataan Similarity Check" baru wajib untuk Sidang Tugas Akhir (bukan seminar proposal)
- Nama/NIM/judul di berkas harus sama persis dengan data ULT

**Draft Coach:** tetap terblokir ("Turnitin license is required.", 0/3 kuota terpakai) -> menunggu
pengaktifan lisensi oleh admin Turnitin UMB; form "Laporkan masalah" Draft Coach juga sudah diisi.
