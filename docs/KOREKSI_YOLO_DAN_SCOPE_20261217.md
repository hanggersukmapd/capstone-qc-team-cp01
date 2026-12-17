# Koreksi: YOLO, Scope Part, dan Peran Model — 17 Des 2026

Dokumen ini menjawab temuan Rifan (17 Des 2026, 11:16–11:31) dan menetapkan apa
yang sudah benar, apa yang masih usang, dan apa yang harus diputuskan sebelum ada
dokumen yang diubah.

Sumber angka: `docs/FAKTA_PROJECT.md`, `docs/defect_taxonomy.md`,
`src/shared/constants.py`, `src/ml/infer.py`, `app/model/predictor.py`.

---

## 1. Tiga klaim Rifan, diverifikasi satu per satu

### Klaim A — "Bukannya mas Wafiq model juga ya"

**Tidak tertulis di dokumen mana pun.** Pembagian peran yang tercatat:

| Sumber | Wafiq | Rifan | Sukma |
|---|---|---|---|
| `proposals/wafiq_dataset.md` | Dataset & Anotasi | — | — |
| `proposals/rifan_cv_api.md` | — | Deteksi Luas & Lokasi Cacat (CV + API) | — |
| `proposals/sukma_dashboard.md` | — | — | Dashboard & UI/UX |
| `README.md` | Dataset & Anotasi | CV + YOLO | Dashboard & UI/UX |

Tidak ada satu dokumen pun yang menugaskan Wafiq ke bagian model. Kalau Wafiq
memang ikut mengerjakan model, itu kenyataan lapangan yang belum masuk dokumen —
dan **hanya Wafiq yang bisa mengonfirmasi**. Jangan diubah atas dasar pesan
Rifan saja, karena ini akan mengubah Bab 1 proposal (pembagian tugas) dan
halaman persetujuan yang sedang menunggu ACC.

### Klaim B — "1 part saja, yang UPPR-CVR, jadi 4 kelas"

**Benar secara aritmetika, dan konsekuensinya besar.** Semua `silver_streak`
(260 citra) berasal dari part GRILLE. Kalau scope dikunci ke UPPR-CVR saja:

| Kelas | UPPR-CVR | GRILLE | Kalau 1 part (UPPR-CVR) |
|---|---|---|---|
| short_shot | 92 | 174 | 92 |
| flash | 161 | 0 | 161 |
| silver_streak | 0 | 260 | **hilang** |
| filter_media_over | 67 | 0 | 67 |
| minus_collar | 235 | 0 | 235 |
| OK | 365 | 880 | 365 |
| **Total** | **920** | **1.314** | **920** |

- NG jadi 555, OK 365, total 920 citra (bukan 2.234).
- Kelas cacat jadi **4**: short_shot, flash, filter_media_over, minus_collar.
- Rasio NG:OK jadi 1,52 : 1 (sebelumnya 0,79 : 1) — lebih seimbang, ini sisi baiknya.
- `filter_media_over` tetap 67 citra, yaitu 12% dari NG. Masih kelas tersepi.
- Split 80/10/10 menjadi 736 / 92 / 92 citra.

Catatan penting: checkpoint aktif (`models/dinov2_semi_10shot_s42.pt`) memang
**hanya memuat 3 kelas** — short_shot, flash, minus_collar (lihat
`MODEL_CLASS_MAP` di `src/ml/infer.py:24` dan `app/model/predictor.py:44`).
Jadi bahkan `filter_media_over` pun belum ada di dalam model. Scope 4 kelas
belum menutup jarak itu.

### Klaim C — "Isinya belum berubah, masih tentang YOLO"

**Setengah benar.** Tergantung dokumen mana yang dibaca:

| Dokumen | YOLO | DINOv2 | Status |
|---|---|---|---|
| `PROPOSAL_PENELITIAN_..._rev3.docx` (aktif, sudah dikirim) | 4 tabel + daftar pustaka | 19 | **SUDAH BENAR** |
| `LAPORAN_CAPSTONE_TEMPLATE2026-FULL_Sukma_20261213.docx` | 4 tabel + daftar pustaka | 16 | **SUDAH BENAR** |
| `LAPORAN_CAPSTONE_BAB1-5_Sukma_20261206.docx` | 4 tabel + daftar pustaka | 19 | **SUDAH BENAR** |
| `TB1_Capstone_...docx` | **30** | **0** | USANG — jangan dipakai |
| `UTS_Capstone_...docx` | **17** | 0 | USANG — jangan dipakai |
| `README.md`, `proposals/rifan_cv_api.md`, `proposals/team_unified.md`, `proposals/wafiq_dataset.md` | puluhan | 0 | USANG — proposal tim pra-pivot |

Di proposal rev3 dan laporan BAB 1–5, YOLO hanya muncul di tiga tempat yang
justru **seharusnya** ada:

1. Paragraf 232 — "Alternatif 1: deteksi objek dengan YOLO", yaitu alternatif
   yang dipertimbangkan lalu **ditolak**, lengkap dengan alasannya.
2. Paragraf 236 — justifikasi pemilihan Alternatif 3 (DINOv2 + kepala
   klasifikasi + mesin aturan + RAG) dengan empat alasan.
3. Tabel penelitian terdahulu (4 baris) dan Daftar Pustaka (Jocher, Thurston,
   Yang, Han/Li, Liang) — sebagai rujukan studi, bukan sebagai metode.

Jadi tidak ada yang perlu diperbaiki di proposal rev3. Kalau Rifan melihat
"masih YOLO", yang ia buka kemungkinan TB1/UTS atau salah satu `proposals/*.md`
tim lama.

---

## 2. Kalau benar-benar pindah ke YOLO: apa yang berubah

Jawaban singkat: **banyak, dan bukan sekadar ganti nama model.** Ini pindah
paradigma dari klasifikasi citra ke deteksi objek. Rincian per bagian:

| Bagian laporan | Sekarang (DINOv2) | Kalau YOLO | Berat |
|---|---|---|---|
| Bab II landasan teori | Klasifikasi citra, DINOv2 self-supervised, kepala klasifikasi | Object detection, anchor-free, decoupled head, box regression, NMS | Sub-bab ganti total |
| Bab III/IV alternatif solusi (par. 231–236) | Alternatif 1 = YOLO, **ditolak**; pilih Alternatif 3 | Justifikasi **dibalik**: YOLO jadi pilihan, DINOv2 jadi alternatif yang ditolak | 6 paragraf ditulis ulang |
| Batasan penelitian (par. 130) | "image-level, bukan lokalisasi; mAP dan IoU tidak dipakai" | Batasan ini **harus dihapus** — mAP dan IoU justru jadi metrik utama | 1 butir dihapus, ruang lingkup berubah |
| Metrik evaluasi (par. 252) | Akurasi, precision, recall, F1 per kelas + makro | mAP50, mAP50-95, precision-recall curve, IoU threshold | Paragraf ganti total |
| Dataset | Label per folder (klasifikasi), `data/annotated/` **kosong** | Wajib anotasi bounding box 989 citra NG (atau 555 kalau 1 part) | **Kerja baru berhari-hari** |
| Kontrak data | `src/ml/data.yaml` `nc: 5`, names saja | Sama, tapi butuh `images/` + `labels/*.txt` per citra | Format baru |
| Checkpoint | `dinov2_semi_10shot_s42.pt` (degenerate, 3 kelas) | Buang, latih `yolov8n.pt` dari nol | Retrain penuh |
| `src/ml/dinov2_seg.py` | Dipakai | Tidak dipakai lagi | File mati |
| `app/model/predictor.py` | Loader DINOv2 | Loader Ultralytics; bentuk payload `boxes` tetap | Sedang |
| Antarmuka web | Kotak indikatif (karena tak ada bbox) | Kotak jadi hasil nyata | **Membaik** — satu-satunya bagian yang untung |
| Kontribusi (par. 256) | "kontrak data 2.234 citra, image-level" | Kontrak data berbbox | Ditulis ulang |
| RAG / penjelasan | Sudah ada, belum tersambung | Sama, tidak terpengaruh | Nol |

Yang paling mahal bukan laporan, tapi **anotasi ulang**: 989 citra NG harus
digambar kotaknya satu per satu di Label Studio. Itu pekerjaan Wafiq, bukan
pekerjaan Sukma, dan tidak bisa diselesaikan dalam satu malam sebelum Sempro.

---

## 3. Haruskah bertanya ke Wafiq dulu? Ya. Ini alasannya

Bukan karena sopan santun, tapi karena tiga hal yang diputuskan itu **milik Wafiq**:

1. **Anotasi bounding box** — pindah ke YOLO berarti Wafiq harus menggambar
   kotak pada 555–989 citra. Itu beban kerja baru untuk dia, bukan untuk Sukma
   atau Rifan.
2. **Scope 1 part** — memilih UPPR-CVR saja berarti membuang 1.314 citra
   (59% dataset) dan menghapus satu kelas. Itu keputusan taksonomi, dan
   taksonomi adalah domain Wafiq.
3. **Kontrak data** — Wafiq yang menyerahkan split + `data.yaml` ke Rifan.
   Kalau format berubah dari folder-klasifikasi ke YOLO bbox, kontrak yang dia
   pegang ikut berubah.

Tambahan: Rifan sendiri menyebut "Wafiq model juga". Kalau itu benar, keputusan
YOLO adalah keputusan Wafiq + Rifan bersama, dan tugas Sukma hanya menyesuaikan
laporan — bukan memutuskan lebih dulu lalu memberi tahu.

---

## 4. Tiga opsi, dengan konsekuensinya

### Opsi A — Tetap DINOv2, jangan ubah apa pun (rekomendasi untuk Sempro)

- Dokumen: **0 perubahan**. Proposal rev3 sudah benar dan sudah dikirim.
- Risiko: penguji bertanya "kenapa tidak YOLO?" — jawabannya sudah ada di
  paragraf 232–236, tinggal dibaca.
- Kerja tambahan: nol.
- Cocok kalau: target utama adalah lolos Sempro dengan dokumen yang sudah ACC.

### Opsi B — Tetap DINOv2, tapi persempit scope ke 1 part / 4 kelas

- Dokumen berubah: angka dataset 2.234 → 920, tabel taksonomi 5 → 4 kelas,
  Lampiran 1 & 2, abstrak, Bab III ruang lingkup, dan seluruh dokumen demo.
- Kerja tambahan: nol anotasi (label per folder tetap dipakai), hanya
  penyaringan data + penyuntingan angka.
- Risiko: `silver_streak` hilang, padahal kelas itu satu-satunya kategori
  Surface. Kategori jadi hanya Dimensional — argumen "variasi jenis cacat"
  melemah.
- Cocok kalau: Wafiq memang sudah menyepakati 1 part dan ingin dataset lebih
  seimbang.

### Opsi C — Pindah ke YOLO

- Dokumen berubah: 8 bagian besar (tabel di atas), termasuk pembalikan
  justifikasi di Bab III/IV.
- Kerja tambahan: anotasi bbox 555–989 citra + retrain + ganti loader.
- Risiko: **tidak selesai sebelum Sempro.** Anotasi manual tidak bisa
  dipercepat tanpa menurunkan kualitas label.
- Untung: kotak di layar jadi hasil nyata, bukan indikatif. Ini keberatan
  teknis paling sering dari penguji.
- Cocok kalau: targetnya Sidang TA, bukan Sempro — dikerjakan setelah Sempro
  lolos, dengan jadwal 1–2 bulan.

---

## 5. Rekomendasi

**Untuk Sempro: Opsi A.** Jangan sentuh proposal rev3, jangan ubah scope,
jangan pindah ke YOLO. Alasannya bukan karena YOLO jelek, tapi karena:
proposal sudah dikirim dan menunggu ACC; dan YOLO menuntut anotasi bbox yang
belum ada sama sekali (`data/annotated/` berisi 0 berkas).

**Untuk sesudah Sempro: buka Opsi C sebagai rencana TA.** Tulis di catatan
revisi bahwa perbandingan DINOv2 vs YOLO adalah agenda evaluasi TA. Ini
mengubah kelemahan menjadi rencana kerja, dan itu justru poin plus di Sidang.

Kalau Wafiq menjawab "iya saya pegang model juga" dan "1 part saja", maka
Opsi B dijalankan **setelah** ACC turun, bukan sekarang.

---

## 6. Pertanyaan untuk Wafiq — siap dikirim

Kirim apa adanya, jangan dirangkum:

> Wiq, dua hal mau saya pastiin sebelum saya sentuh dokumen lagi.
>
> 1. Rifan bilang kamu pegang bagian model juga. Di dokumen yang saya pegang,
>    kamu tercatat di Dataset & Taksonomi, dan model di Rifan. Yang benar yang
>    mana? Kalau kamu memang ikut model, saya perbaiki pembagian tugas di Bab 1
>    dan saya kabari Bu Dhanny karena halaman persetujuan sedang menunggu ACC.
>
> 2. Soal "1 part saja, UPPR-CVR" — itu sudah kamu sepakati atau masih usulan?
>    Kalau iya, konsekuensinya: silver_streak hilang total (260 citra, semua dari
>    GRILLE), kelas cacat jadi 4, total dataset jadi 920 citra bukan 2.234. Saya
>    perlu tahu ini keputusan atau belum, karena kalau sudah, angka di semua
>    dokumen harus saya ubah, termasuk yang sudah dikirim ke Bu Dhanny.
>
> Satu lagi: Rifan bilang laporan masih YOLO. Saya sudah cek — proposal rev3 dan
> laporan BAB 1–5 sudah DINOv2; YOLO cuma muncul sebagai alternatif yang ditolak
> dan sebagai penelitian terdahulu. Yang masih YOLO itu TB1, UTS, dan
> `proposals/*.md` tim lama. Tolong jangan pakai file itu sebagai acuan.

---

## 7. Yang sudah diluruskan di repo (17 Des 2026)

Komentar usang yang menyebut YOLO sebagai metode aktif sudah dinetralkan di
`src/shared/constants.py`, `src/ml/data.yaml`, dan `src/frontend-uiux/app.js`.
Dokumen proposal tim lama (`README.md`, `proposals/rifan_cv_api.md`,
`proposals/team_unified.md`, `proposals/wafiq_dataset.md`) diberi banner USANG
di bagian atas agar tidak dipakai sebagai acuan.

Yang **tidak** disentuh: proposal rev3, laporan BAB 1–5, `docs/FAKTA_PROJECT.md`,
`docs/defect_taxonomy.md`. Semuanya sudah konsisten dengan sistem DINOv2 dan
menunggu keputusan, bukan menunggu suntingan.
