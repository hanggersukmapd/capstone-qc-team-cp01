# Rencana Eksekusi — Arahan Bu Dhany (14 Des 2026)

Dasar: `docs/CATATAN_SEMINAR.md`, `docs/FAKTA_PROJECT.md`, template 2026.
Berkas kerja: `proposals/guide_captsone/LAPORAN_CAPSTONE_TEMPLATE2026-FULL_Sukma_20261213.docx`
(341 paragraf, 8 tabel, sudah direstrukturisasi ke template 2026, masih ada **29 penanda TODO**).

Berkas lama `LAPORAN_CAPSTONE_BAB1-5_Sukma_20261206.docx` = cadangan, jangan diedit lagi.
Generator lama: `docs/laporan/build_laporan.py` (+ `build_bab2_3.py`, `build_bab4_5.py`, `build_uts_gaps.py`).

---

## Ringkasan: 29 TODO dibagi 4 paket

| Paket | Isi | Bisa dikerjakan tanpa data baru? | Jumlah item |
|---|---|---|---|
| **A** | Perbaikan yang saya bisa kerjakan sekarang (teks + gambar) | Ya | 18 |
| **B** | Butuh data kantor Wafiq | Tidak | 2 |
| **C** | Butuh angka model Rifan | Tidak | 2 |
| **D** | Keputusan kamu / pembimbing | Tidak | 4 |

Aturan main: Bab I 1.1–1.4 dan rumusan masalah **tidak disentuh** (sudah lolos dosen).

---

## PAKET A — bisa langsung dieksekusi

### A1. Bersihkan klaim hasil (prioritas 1, paling sering jadi temuan penguji)

Cari `sudah|telah|berhasil|menghasilkan|diuji` → 24 temuan, tapi hanya 6 yang bermasalah
(sisanya di halaman pengesahan/kata pengantar/teori, sah):

| Lokasi | Sekarang | Jadi |
|---|---|---|
| 3.7 (¶232) | "Antarmuka kiosk **sudah berjalan** … **telah diuji** dengan citra produksi nyata" | Pindah jadi 4.4.3 "rancangan antarmuka yang diusulkan"; kalau tetap menyebut purwarupa, tulis eksplisit "purwarupa internal, bukan luaran penelitian" |
| 4.5.3 (¶289) | "**Hasil** pengujian model dan sistem dirangkum pada Tabel 4.1" | "**Rencana** pengujian …" — isi tabel = metode + indikator keberhasilan, bukan angka |
| 4.5.4 (¶296) | "Dashboard rekapitulasi **disusun** sebagai lapisan terpisah" | "Dashboard rekapitulasi **direncanakan** disusun …" → pindah ke 4.2.3/4.4.3 |
| 5.1 (¶302) | "Pengembangan **berhasil menghasilkan** antarmuka kiosk …" | Tulis ulang jadi 3 butir Kesimpulan Sementara (lihat A2) |
| 4.5 / 4.5.1 (¶279–282) | Seluruh "Implementasi dimulai dari kontrak data …" | **Hapus seluruh sub-bab 4.5** (arahan Bu Dhany) |
| Tabel 4.1 | Baris status "Lolos" untuk 5 aspek | Ganti jadi tabel rencana uji: kolom `No | Aspek uji | Metode | Indikator keberhasilan` |

### A2. Bab V → KESIMPULAN SEMENTARA
- Judul `BAB V KESIMPULAN DAN SARAN` → `BAB V KESIMPULAN SEMENTARA`
- 5.1 diganti 3 butir bernomor, semua kata "direncanakan/diharapkan", tanpa saran
- **5.2 Saran dihapus**; isinya (checkpoint, lokalisasi, RAG, audit antar-shift, uji lapangan) pindah jadi butir 3
- Hapus Gambar 5.1 kalau isinya cuma rencana TA (opsional, tanya pembimbing)

### A3. Hapus 4.5 Implementasi, isi ulang penomoran
- 4.5.1/4.5.2/4.5.3/4.5.4 dibuang
- 4.5.4 "Dashboard dan Pengolahan Data" → isinya jadi bagian 4.4.3 (Disain Produk Diusulkan)
- Sub-bab setelah 4.5 tidak ada (4.5 terakhir sebelum Bab V) → aman, tidak ada penomoran bergeser
- Catatan: CATATAN_SEMINAR menyebut template melompat 4.4.3→4.4.5, tetapi file template aktual memakai **4.4.4**. Pakai 4.4.4.

### A4. Isi slot [BELUM ADA] yang datanya sudah ada (dari FAKTA_PROJECT + sistem nyata)

| Slot | Sumber isi | Bentuk |
|---|---|---|
| 4.2.1 Fungsi Utama Produk | FR-1…FR-7 yang sudah ada di 4.3.3 | daftar bernomor, bukan satu paragraf |
| 4.2.3 Batasan Produk | FAKTA_PROJECT §2: label image-level, kelas timpang antar part, `filter_media_over` 67 citra, folder NG-SILVER kosong; + ruang lingkup dari 1.7 | daftar bernomor; sekalian jadi tempat pindahan 1.7 |
| 4.3.1 Hardware | arahan dosen: **satu paragraf** (1 PC tanpa GPU + kamera + layar kiosk) | 3–4 kalimat, **tanpa tabel** |
| 4.3.2 Software | arahan dosen: **satu paragraf** (PHP, JavaScript, SQLite, HTML, CSS untuk TA; Python/PyTorch/FastAPI untuk purwarupa) | 3–4 kalimat, **tanpa tabel versi** |
| 4.4.4 Rencana Implementasi + Pengujian | timeline TA Des 2026–Jul 2027 + tanggal Capstone; tabel metode uji dari 3.5 | Gantt (tabel bulan × aktivitas, matplotlib PNG) + tabel rencana uji |
| 1.6 Skenario Pemanfaatan Produk | alur operator: ambil citra → inferensi → verdict → panel keterangan → tindakan → rekam | narasi 1 paragraf + daftar alur 5 langkah |
| 3.7/4.4.4 Timeline | — | lihat A5 |
| Lampiran 2 "Hasil Wawancara" | metode = document analysis, **tidak ada wawancara** | **ganti judul** jadi "Lampiran 2. Prosedur Pengolahan Data" (isi: 5 tahap audit → subset → rekap) |

### A5. Timeline 3.x + Gantt 4.4.4
Belum ada di mana pun. Buat satu tabel sumber, dipakai dua tempat:
- 3.x Timeline Penelitian (narasi + tabel aktivitas × bulan)
- 4.4.4 Gantt Chart (gambar batang, matplotlib, abu-abu, gaya sama dengan wireframe)
- Isi: audit data (Des) → kontrak 4 kelas (Des) → antarmuka kiosk (Des–Jan) → perbaikan checkpoint (Jan–Feb) → mesin aturan + RAG (Feb–Mar) → metrik evaluasi (Mar–Apr) → dashboard (Apr–Mei) → uji lapangan (Mei–Jun) → laporan TA (Jun–Jul)

### A6. Wireframe 2 halaman
- **Ada**: `docs/laporan/figures/gambar_4_6_dashboard_wireframe.png` (dashboard) — sesuai arahan
- **Belum**: wireframe **kiosk operator** (umpan citra besar, verdict besar, skor 0–100, panel kanan kelas+severity+luas+tindakan, footer total/OK/NG)
- Buat baru: kotak abu-abu + label, tanpa warna/ikon, simpan `gambar_4_x_wireframe_kiosk.png`
- Jangan pakai screenshot kiosk asli sebagai "rancangan" (itu klaim implementasi)

### A7. Rapikan slot "tidak ada di template 2026"
1.7 Ruang Lingkup, 1.8 Target Luaran, 2.3 Kerangka Pemikiran, 3.4 Data, 3.5 Pengujian, 3.6 Metrik, 3.7 Hasil Awal, 4.5.4 Dashboard = **8 sub-bab** yang tidak ada di template.
Arahan: pindahkan isinya, hapus judulnya.
- 1.7 → 4.2.3 | 1.8 → 1.6 | 2.3 → 2.2 Studi Terkait | 3.4 → 3.2 Instrumen | 3.5+3.6 → 4.4.4 | 3.7 → hapus | 4.5.4 → 4.4.3

### A8. Regenerasi daftar + verifikasi
- Rebuild DAFTAR ISI / TABEL / GAMBAR / LAMPIRAN (sekarang 50/5/11/1 entri, akan berubah)
- `python tools/audit/check_facts.py` → angka 920 / 555 / 365 / 555+365 harus konsisten
- Sapu ulang kata `sudah|telah|berhasil|menghasilkan` → target 0 temuan klaim
- Cek daftar pustaka 24 entri tetap sinkron dengan sitasi di teks

---

## PAKET B — butuh data kantor Wafiq (tanya Wafiq, jangan dikarang)

| Slot | Yang dibutuhkan |
|---|---|
| 1.5.1 Analisis Manufakturabilitas | siklus cetak (detik), kapasitas per shift, reject rate aktual, jumlah part/hari |
| 1.5.3 Analisis Karakteristik Produk | material plastik (PP/ABS?), dimensi part, toleransi kritis, fungsi part di rakitan |

Kalau Wafiq tidak bisa kasih angka: tulis kualitatif dari ISO 20457 + Krevera, dan **jangan** sebut angka reject rate.

## PAKET C — butuh Rifan

| Slot | Status |
|---|---|
| Metrik model (acc/prec/recall/F1) | **belum sah** — checkpoint kolaps ke Background, mIoU 0,8812 dari bug metrik |
| Tabel 4.1 baris model | tulis `[PERLU DATA RIFAN]`, jangan diisi angka notebook |

Aman untuk seminar proposal: proposal = rencana, metrik belum wajib ada. Yang wajib: jangan mengklaim.

## PAKET D — keputusan kamu / pembimbing

1. Apakah 1.7/1.8 tetap dipertahankan (duplikat) atau dihapus setelah dipindah ke 4.2.3/1.6?
2. Kiosk screenshot (Gambar 4.4/4.5) tetap dipakai sebagai "tampilan purwarupa" atau dibuang sama sekali?
3. Lampiran 2: ganti judul jadi Prosedur Pengolahan Data, atau isi wawancara asli (butuh narasumber)?
4. Urutan: minta ttd pembimbing dulu, atau submit ke Bu Dhany dulu (risiko dua versi)?

---

## Urutan kerja

1. A1 + A2 + A3 (klaim, Bab V, hapus 4.5) — paling berdampak, sekali edit
2. A7 (pindahkan isi 8 sub-bab liar) — menentukan penomoran final
3. A4 (isi 6 slot kosong)
4. A5 + A6 (timeline, Gantt, wireframe kiosk)
5. A8 (regenerasi daftar + check_facts + sapu klaim)
6. B, C diisi menyusul; D diputuskan sebelum submit

Selesai A1–A8 = dokumen lolos kriteria "tidak ada klaim hasil, struktur 4 bab, slot wajib terisi".
