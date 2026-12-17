# Catatan Garis Bawah — Mengusung Project ke Seminar Proposal

Dibuat 14 Des 2026. Sumber: arahan dosen kelas CP (Bu Dhany, 14 Des), template proposal TI 2026,
template Bab IV Capstone, dan `docs/FAKTA_PROJECT.md`.
Angka di dokumen ini WAJIB sama dengan `docs/FAKTA_PROJECT.md`. Kalau beda, dokumen yang salah.

---

## 0. Tiga hal yang paling menentukan lolos/tidak

1. **Rumusan masalah ada di BAB I dan berbentuk kalimat tanya.** Ini yang bikin dosen menolak 2 dokumen
   anggota lain. Sudah ada di laporan (1.2, tiga butir tanya) — jangan dihapus saat restrukturisasi.
2. **Satu laporan, bukan dua.** Satu file disubmit ke dosen pembimbing (untuk sidang, nilai UAS) dan ke
   dosen kelas CP (nilai TB2). Struktur mengikuti template proposal; isi Bab IV mengikuti kerangka CP
   dengan 4.5 Implementasi dihilangkan.
3. **Tidak ada klaim implementasi/hasil.** Aplikasi belum jadi, bukan jalur PHKM. Proposal = rencana.
   Semua kalimat "sudah berjalan / sudah diuji / menghasilkan" harus jadi "direncanakan / akan".

---

## 1. Struktur dokumen — 4 bab, bukan 2

Dua template yang dikirim dosen isinya sama-sama BAB I–IV. Bedanya hanya nama & isi Bab IV.
Bab IV keduanya sama-sama "bukan implementasi", jadi bisa jadi satu dokumen.

| Template Proposal TI 2026 | Template Bab IV Capstone |
|---|---|
| BAB I Pendahuluan | — |
| BAB II Tinjauan Pustaka: 2.1 Teori Utama, 2.2 Teori Pendukung, 2.3 Penelitian Terdahulu, 2.4 Gap Penelitian | — |
| BAB III Metode Penelitian: 3.1 Pendekatan, 3.2 Desain, 3.3 Subjek, 3.4 Instrumen, 3.5 Tahapan, 3.6 Teknik Pengumpulan Data, 3.7 Timeline | — |
| **BAB IV Hasil yang Diharapkan**: 4.1 Pencapaian Tujuan, 4.2 Kontribusi | **BAB IV Gambaran Pengembangan Produk**: 4.1 Gambaran Sistem (4.1.1 Saat Ini, 4.1.2 Target, 4.1.3 Umum), 4.2 Gambaran Sistem Dikembangkan (4.2.1 Fungsi Utama, 4.2.2 Karakteristik Pengguna, 4.2.3 Batasan), 4.3 Requirements (4.3.1 Hardware, 4.3.2 Software, 4.3.3 Functional, 4.3.4 Non-Functional), 4.4 Solusi Ditawarkan (4.4.1 Solusi 1, 4.4.2 Proses Pemilihan, 4.4.3 Disain Produk Diusulkan, 4.4.5 Rencana Implementasi + Gantt + Metode Pengujian), **4.5 Implementasi → DIHAPUS** |
| Daftar Pustaka, Lampiran (Kartu Asistensi) | — |

Catatan template: penomoran template CP melompat 4.4.3 → 4.4.5 (4.4.4 tidak ada). Jangan bingung,
dan jangan ikut melompat di dokumen sendiri.

### Pemetaan laporan sekarang → struktur proposal

| Sekarang (laporan) | Jadi | Tindakan |
|---|---|---|
| Halaman judul "LAPORAN CAPSTONE PROJECT" | "PROPOSAL PENELITIAN" | ganti label |
| BAB I 1.1 Latar Belakang, 1.2 Rumusan Masalah, 1.3 Tujuan, 1.4 Manfaat, 1.5 Ruang Lingkup, 1.6 Target Luaran | tetap | **aman, jangan diubah** |
| BAB II Landasan dan Analisis Solusi (2.1 Teori 2.1.1–2.1.6, 2.2 Penelitian Terdahulu, 2.3 Kerangka Pemikiran, 2.4 Alternatif Solusi, 2.5 Solusi Dipilih) | BAB II Tinjauan Pustaka (2.1 Teori Utama, 2.2 Teori Pendukung, 2.3 Penelitian Terdahulu, 2.4 Gap Penelitian) | petakan, tidak perlu tulis ulang. 2.4 Alternatif Solusi + 2.5 Solusi Dipilih **pindah** ke Bab IV 4.4 |
| BAB III Metode Pengembangan (3.1 Tahapan, 3.2 Metode, 3.3 Data, 3.4 Perangkat, 3.5 Pengujian, 3.6 Metrik, 3.7 Hasil Awal) | BAB III Metode Penelitian (3.1 Pendekatan, 3.2 Desain, 3.3 Subjek, 3.4 Instrumen, 3.5 Tahapan, 3.6 Teknik Pengumpulan Data, **3.7 Timeline ← belum ada, harus dibuat**) | 3.5 Pengujian + 3.6 Metrik pindah ke 4.4.5 |
| 3.7 Hasil Awal dan Pengujian Prototipe | hapus dari Bab III | isinya klaim hasil → lihat §4 |
| BAB IV Perancangan, Implementasi, dan Evaluasi (4.1 Gambaran Sistem, 4.2 Analisis Kebutuhan, 4.3 Desain, 4.4 Implementasi, 4.5 Pengujian dan Evaluasi, 4.6 Dashboard) | BAB IV: 4.1 Gambaran Sistem, 4.2 Gambaran Sistem Dikembangkan, 4.3 Requirements, 4.4 Solusi Ditawarkan | 4.1/4.2 sudah cocok. **4.4 Implementasi dibuang**, 4.5 → jadi rencana pengujian di 4.4.5, 4.6 Dashboard → jadi rancangan di 4.4.3 |
| BAB V 5.1 Kesimpulan + 5.2 Rencana Pengembangan pada TA | **KESIMPULAN SEMENTARA** bernomor 1,2,3 | buang 5.2, buang semua kata "saran/rekomendasi" |

**Tambahan wajib yang belum ada di laporan:** 3.7 Timeline Penelitian, 4.3.1 Hardware, 4.3.2 Software,
4.4.1–4.4.2 Solusi & Proses Pemilihan, 4.4.5 Rencana Implementasi + Gantt, wireframe.

---

## 2. Rumusan masalah & tujuan — sudah beres, jangan dirusak

Rumusan masalah yang ada (3 butir, semuanya kalimat tanya) tetap dipakai:

1. Bagaimana merancang antarmuka kiosk inspeksi yang dapat dibaca dan dioperasikan operator lantai
   produksi tanpa latar belakang teknis, serta menyajikan *verdict* mutu beserta alasannya dalam satu layar?
2. Bagaimana mengolah dan memvalidasi 920 citra produksi nyata menjadi kontrak data yang konsisten,
   yaitu empat kelas cacat ditambah satu kelas OK yang seragam pada seluruh berkas model, basis
   pengetahuan, dan antarmuka?
3. Bagaimana merancang *dashboard* rekapitulasi mutu yang angkanya konsisten, yaitu total selalu sama
   dengan jumlah OK ditambah NG, sehingga dapat dipakai *supervisor* untuk memantau tren dan mengaudit
   keputusan antar-*shift*?

Uji cepat sebelum submit: setiap butir harus (a) berawalan "Bagaimana", (b) berakhir "?", (c) bisa
dijawab oleh 1.3 Tujuan dengan nomor yang sama, (d) tidak menanyakan hal yang mustahil dijawab dengan
data yang ada. Ketiganya lolos.

Catatan dosen: "rumusan masalah masih di revisi sama dosen pembimbing silahkan, ngak masalah" — jadi
kalau pembimbing minta ubah, ikuti pembimbing. Yang tidak boleh: tidak ada rumusan masalah sama sekali.

---

## 3. Kesimpulan sementara — format & isi

Judul: **KESIMPULAN SEMENTARA** (bukan "5.1 Kesimpulan", bukan "Kesimpulan dan Saran").

Pola kalimat pembuka (contoh dosen):
> Berdasarkan latar belakang permasalahan dan landasan teori yang telah diuraikan, dapat dirumuskan
> beberapa kesimpulan sementara dalam rencana penelitian ini sebagai berikut:

Isi 3 butir yang selaras dengan rumusan masalah, semua memakai kata "direncanakan/diharapkan":
1. Kondisi saat ini: inspeksi mutu masih visual oleh operator → tidak konsisten antar-*shift*, tidak
   terekam, rekapitulasi manual.
2. Rancangan yang diusulkan: kiosk + mesin aturan + *dashboard* diharapkan membuat keputusan mutu
   konsisten, tertelusur, dan dapat direkapitulasi otomatis.
3. Arah lanjutan: penelitian ini direncanakan dilanjutkan menjadi Tugas Akhir dengan aplikasi berbasis
   web (PHP, JavaScript, SQLite, HTML, CSS) yang siap diuji di lantai produksi.

**Jangan** menulis saran, rekomendasi, atau harapan normatif ("sebaiknya pabrik…").

---

## 4. Bahaya terbesar: klaim hasil padahal belum ada hasil

`docs/FAKTA_PROJECT.md` §4 menyatakan tegas: kedua *checkpoint* kolaps ke Background, skor mIoU 0,8812
berasal dari bug metrik (kelas absen diberi IoU = 1,0), 24 varian *wiring* tidak ada yang diskriminatif.
**Belum ada satu pun metrik performa model yang sah untuk dilaporkan.**

Kalimat di laporan yang HARUS diubah (semuanya klaim implementasi):

| Lokasi | Kalimat sekarang | Ganti jadi |
|---|---|---|
| 3.7 | "Antarmuka kiosk sudah berjalan pada satu layar dan telah diuji dengan citra produksi nyata dari dua part" | pindahkan ke 4.4.3 sebagai "rancangan antarmuka yang diusulkan"; kalau mau tetap menyebut prototipe, sebut eksplisit sebagai "purwarupa internal, bukan bagian luaran penelitian" |
| 4.4 | "Implementasi dimulai dari kontrak data bersama…" | hapus seluruh sub-bab 4.4 |
| 4.5 | "Hasil pengujian model dan sistem dirangkum pada Tabel 4.1" + Tabel 4.1 | ubah jadi "Rencana Pengujian" — tabel berisi metode & indikator keberhasilan, bukan angka hasil |
| 4.6 | "Dashboard rekapitulasi disusun sebagai lapisan terpisah" | "Dashboard direncanakan disusun sebagai lapisan terpisah" |
| 5.1 | "Pengembangan berhasil menghasilkan antarmuka kiosk…" | "Penelitian ini merancang…" |
| 5.2 | "Rencana Pengembangan pada Tugas Akhir: (1) memperbaiki dan memverifikasi ulang checkpoint…" | hapus bab, atau ubah jadi butir 3 kesimpulan sementara |

Aturan praktis: cari kata **"sudah", "telah", "berhasil", "menghasilkan"** di seluruh dokumen. Setiap
temuan harus bisa dipertanggungjawabkan atau dihapus. Di sidang proposal, satu kalimat "sudah diuji"
tanpa bukti metrik cukup untuk dijatuhkan.

---

## 5. Angka yang harus konsisten (dari FAKTA_PROJECT.md)

| Item | Nilai |
|---|---|
| Total citra | 920 |
| NG / OK | 555 / 365 (rasio 1,52 : 1) |
| Kelas | D1 `short_shot` 92 (kritis), D2 `flash` 161 (mayor), D3 `filter_media_over` 67 (mayor), D4 `minus_collar` 235 (kritis), OK 365 |
| Part | 1: PART UPPR-CVR LWR-CVR |
| Bobot severity | kritis 12,0 / mayor 6,0 / minor 2,0 / none 0,0 / unknown 3,0 |
| Coverage NG | 2,0 %; penalti ×4,0, cap 30 |
| Skor maksimum | kritis 49, mayor/luas 69, minor 89, OK 100 |
| Urutan verdict | no defect → ACCEPT; kritis → REJECT; coverage ≥ 2 % → REJECT; mayor → REVIEW; sisanya → ACCEPT |

Cek aritmetika: 92 + 161 + 67 + 235 = 555; 555 + 365 = 920.

Keterbatasan yang **wajib ditulis terbuka**, bukan disembunyikan (ini justru menaikkan kredibilitas):
- Label bersifat *image-level* (klasifikasi), bukan *bounding box* → tidak ada mAP/IoU kotak.
- Scope dipersempit ke satu part: part GRILLE ROOM VENT ASSY (1.314 citra) dan kelas `silver_streak`
  keluar dari dataset penelitian, tetap ada di disk sebagai arsip dan tidak diindeks.
- `filter_media_over` paling sepi (67 citra) → *recall* kelas ini dilaporkan terpisah.
- Folder `PART UPPR-CVR LWR-CVR/NG - SILVER` kosong (0 file), sehingga `silver_streak` keluar taksonomi.

---

## 6. Rancangan software & hardware — cukup satu paragraf

Dosen: "sudah sesimple itu saja." Contoh kalimat siap pakai:

> Rancangan perangkat lunak pada penelitian lanjutan (Tugas Akhir) akan dibangun sebagai aplikasi
> berbasis web menggunakan bahasa pemrograman PHP dan JavaScript, dengan basis data SQLite serta
> antarmuka HTML dan CSS. Perangkat keras yang digunakan adalah satu unit komputer tanpa GPU khusus
> beserta kamera untuk pengambilan citra produk.

Jangan bikin tabel spesifikasi server, jangan bahas *cloud*, jangan janji *real-time* yang belum diukur.
Kalau pembimbing minta lebih rinci, baru tambah.

---

## 7. Wireframe — sketsa sederhana, jangan ribet

Yang dikirim dosen (Net Dash, *monitoring* jaringan MikroTik) hanya **contoh gaya sketsa**, bukan contoh
untuk ditiru. Wireframe sendiri harus kiosk QC:

- **Halaman 1 — Kiosk operator**: area umpan kamera/citra besar, *verdict* besar (ACCEPT/REVIEW/REJECT),
  skor 0–100, panel kanan berisi kelas cacat + tingkat keparahan + luas area + rekomendasi tindakan,
  footer agregat total / OK / NG.
- **Halaman 2 — Dashboard supervisor**: ringkasan total, OK, NG, sebaran 4 kelas cacat, tren antar-*shift*,
  tombol ekspor.

Cukup kotak abu-abu + label. Tidak perlu warna, ikon, atau *high-fidelity*. Sebut di teks: "Gambar 4.x
Rancangan Antarmuka Kiosk (wireframe)". Dua halaman sudah cukup untuk seminar.

---

## 8. Urutan kerja & titik keputusan

1. Rapikan Bab I–IV sesuai §1 (Bab I tidak disentuh).
2. Bersihkan klaim hasil sesuai §4 — ini yang paling sering jadi temuan penguji.
3. Lengkapi yang belum ada: 3.7 Timeline, 4.3.1/4.3.2, 4.4.1/4.4.2, 4.4.5 + Gantt, wireframe.
4. Tulis Kesimpulan Sementara sesuai §3.
5. Cek konsistensi angka dengan `docs/FAKTA_PROJECT.md` (`python tools/audit/check_facts.py`).
6. **Keputusan:** minta ttd dosen pembimbing dulu, baru submit ke dosen kelas CP.
   - Untung: kartu bimbingan ULT terisi, dokumen sudah "disetujui".
   - Risiko: kalau dokumen masih kasar, pembimbing minta revisi → jadwal geser.
   - Aman: pastikan langkah 1–5 selesai sebelum minta ttd.
7. Submit satu file ke dua dosen. Kalau pembimbing minta revisi rumusan masalah, revisi lalu
   kirim versi final ke keduanya — jangan kirim dua versi berbeda ke dua dosen.

Kalau waktu mepet, prioritas dosen kelas CP jelas: **"yg penting pas TB2 ada saja hasil laporannya."**
Dokumen ada dan rumusan masalah ada > dokumen sempurna tapi terlambat.

---

## 9. Checklist cepat sebelum submit

- [ ] Rumusan masalah = kalimat tanya, ada di Bab I
- [ ] Tujuan 1:1 dengan rumusan masalah
- [ ] Satu file untuk dua dosen (bukan dua versi)
- [ ] Bab IV tidak ada 4.5 Implementasi
- [ ] Tidak ada kata "sudah/telah/berhasil/menghasilkan" untuk hal yang belum ada
- [ ] Kesimpulan Sementara bernomor, tanpa saran
- [ ] Timeline 3.7 dan Gantt 4.4.5 ada
- [ ] Wireframe 2 halaman terlampir
- [ ] Hardware/Software satu paragraf, sesuai §6
- [ ] Semua angka cocok dengan FAKTA_PROJECT.md
- [ ] Keterbatasan (image-level, kelas timpang, filter_media_over 67) ditulis terbuka
- [ ] Sitasi APA 7 lewat reference manager (Mendeley/Zotero)
- [ ] Kartu Asistensi dilampirkan
