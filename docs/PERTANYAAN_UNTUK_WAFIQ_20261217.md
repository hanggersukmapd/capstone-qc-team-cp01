# Pertanyaan untuk Wafiq — 17 Des 2026

Konteks: Wafiq menyerahkan dataset (2.234 citra berlabel per folder) lalu tidak
pernah memeriksa isi repo ini. Ia tidak tahu apa yang sudah dibangun di atas
datanya, dan tidak tahu di mana posisi datanya sekarang. Semua pertanyaan di
bawah ini harus dijawab **sebelum** ada dokumen yang diubah.

Aturan: kirim sebagai daftar bernomor. Jangan dirangkum, jangan digabung.

---

## Blok 1 — Paling mendesak (jawab hari ini)

**1. Peran kamu: dataset saja, atau ikut model juga?**

Rifan bilang "mas Bukannya mas Wafiq model juga ya". Di semua dokumen yang saya
pegang, kamu tercatat di Dataset & Taksonomi dan model di Rifan. Yang benar
mana? Kalau kamu memang ikut bagian model, saya harus perbaiki pembagian tugas
di Bab 1 proposal — dan itu menyangkut halaman persetujuan yang sedang menunggu
ACC. Jadi ini harus jelas sekarang.

**2. "1 part saja, UPPR-CVR" — sudah kamu sepakati atau masih usulan?**

Rifan bilang kamu pernah menyarankan pakai UPPR-CVR saja. Kalau iya, ini
konsekuensinya, tolong kamu cek angkanya:

| | Sekarang (2 part) | Kalau UPPR-CVR saja |
|---|---|---|
| short_shot | 266 (174 GRILLE + 92 UPPR) | 92 |
| flash | 161 | 161 |
| silver_streak | 260 (semua GRILLE) | **0 — hilang** |
| filter_media_over | 67 | 67 |
| minus_collar | 235 | 235 |
| OK | 1.245 | 365 |
| **Total** | **2.234** | **920** |

Kalau scope dikunci ke UPPR-CVR, `silver_streak` hilang total dan kelas cacat
jadi 4, bukan 5. Angka di seluruh dokumen (yang sudah saya kirim ke Bu Dhanny)
harus diubah. Jadi saya perlu tahu: ini keputusan yang sudah kamu ambil, atau
baru usulan yang belum dibahas bertiga?

---

## Blok 2 — Soal dataset yang kamu serahkan

**3. `RAW_IMAGE_PARTS` di laptop ini — itu salinan atau asli?**

Saya cek isinya: 2.234 berkas, dua part, sesuai yang tertulis di taksonomi.
Tapi saya tidak tahu apakah ini arsip lengkap atau hasil saringan. Kalau kamu
masih punya arsip yang lebih besar (misalnya ada part atau kelas yang tidak
kamu kirim ke saya), sebut sekarang — jangan sampai saya klaim "2.234 citra
produksi" padahal itu hasil potongan.

**4. Folder `NG - SILVER` di part UPPR-CVR kosong (0 berkas). Itu memang
kosong dari sananya, atau berkasnya tidak ikut tersalin?**

Saya tulis di taksonomi bahwa folder itu kosong dan diabaikan. Saya perlu
kepastian: memang pabrik tidak pernah mencatat silver_streak di part UPPR-CVR,
atau berkasnya ada tapi hilang saat penyalinan? Ini beda jauh — yang pertama
temuan, yang kedua kehilangan data.

**5. Label per folder itu siapa yang melabeli?**

Saya tahu labelnya berasal dari nama folder (`NG - SHORT MOLD`, `NG - FLASHES`,
dst.), bukan dari kotak. Tapi saya tidak tahu siapa yang menaruh gambar ke
folder itu: kamu, operator pabrik, atau sudah begitu dari arsip? Kalau kamu yang
melabeli, berapa lama, dan apakah ada yang memeriksa ulang?

**6. Apakah pernah ada pengecekan konsistensi label antar pelabel?**

Kalau ada dua orang atau lebih yang melabeli, apakah ada uji kesepakatan
(misalnya Cohen's kappa)? Saya tidak menemukan catatannya di repo. Kalau belum
pernah ada, saya tulis apa adanya sebagai batasan — bukan saya karang angka.

**7. Kelas `filter_media_over` cuma 67 citra. Itu memang sedikit di lapangan,
atau ada berkas yang tidak kamu masukkan?**

67 dari 989 NG = 12%. Saya perlu tahu apakah itu angka nyata produksi atau
angka hasil penyaringan.

---

## Blok 3 — Soal taksonomi (ini domain kamu, saya tidak mau menebak)

**8. Kenapa 5 kelas, bukan 12? Apa yang kamu buang dan atas dasar apa?**

Taksonomi awal 12 kelas, lalu jadi 5. Saya perlu alasan resminya dari kamu,
bukan rekaan saya. Penguji pasti tanya ini.

**9. Severity: kritis / mayor / minor — itu dasar dari mana?**

Saya pakai angka bobot 12 / 6 / 2 di aturan keputusan. Saya perlu tahu dari
mana severity itu ditetapkan: standar ISO, keputusan pabrik, atau kesepakatan
tim? Kalau kesepakatan tim, saya harus bilang begitu ke penguji.

**10. `silver_streak` kamu kasih severity "minor" — tapi cacat ini hanya muncul
di part GRILLE. Itu disengaja?**

Kalau scope pindah ke UPPR-CVR, kelas ini hilang dan kategori "Surface" jadi
kosong (sisanya semua Dimensional). Apakah itu masalah menurut kamu?

---

## Blok 4 — Soal pembagian data

**11. Split train/val/test 80/10/10 dengan seed tetap — kamu yang bikin, atau
saya?**

Saya tidak menemukan berkas split di repo. Proposal menyebut pembagian 1.787 /
224 / 223 dengan seed tetap. Kalau kamu belum pernah bikin, saya harus bikin
dan saya sebutkan di laporan bahwa itu dikerjakan belakangan.

**12. Apakah data pernah dicek duplikat dan berkas rusak?**

Di proposal ada klaim "audit integritas berkas". Saya perlu tahu apakah itu
sudah benar-benar dijalankan atau masih rencana.

---

## Blok 5 — Yang perlu kamu tahu tentang isi laptop ini

Bagian ini bukan pertanyaan, tapi harus kamu baca supaya tidak salah paham
waktu ditanya penguji.

- **Yang sudah jadi:** aplikasi web jalan (kiosk + dashboard), aturan keputusan
  sudah ditulis di `src/shared/constants.py`, taksonomi kamu sudah dipakai di
  `docs/defect_taxonomy.md`, dan 15 berkas pengetahuan cacat ada di
  `data/knowledge/`.
- **Yang belum:** checkpoint model masih degenerate (selalu menebak "latar
  belakang", jadi tidak ada cacat terdeteksi). Karena itu demo memakai label
  asli dari dataset, bukan prediksi model. Ini harus kita sampaikan terbuka.
- **Yang tidak boleh diklaim:** angka akurasi, precision, recall, mAP — belum
  ada yang sah. Jangan sebut angka apa pun saat ditanya.
- **Kelas di dalam checkpoint cuma 3** (short_shot, flash, minus_collar).
  `silver_streak` dan `filter_media_over` belum ada di bobot model.
- **Proposal rev3 sudah DINOv2, bukan YOLO.** YOLO cuma muncul sebagai
  alternatif yang ditolak. Yang masih YOLO itu TB1 dan UTS semester lalu —
  jangan dipakai acuan.
- **Modul RAG ada di proyek tapi belum tersambung ke aplikasi web.** Jangan
  sebut fitur itu aktif.

---

## Ringkasan: yang wajib dikunci sebelum ada perubahan dokumen

| No | Harus dapat jawaban | Kenapa penting |
|---|---|---|
| 1 | Peran Wafiq di model | Mengubah Bab 1 + halaman persetujuan yang menunggu ACC |
| 2 | Scope 1 part / 4 kelas | Mengubah angka di seluruh dokumen yang sudah dikirim |
| 4 | Folder NG - SILVER kosong | Temuan atau kehilangan data — beda perlakuan |
| 9 | Dasar severity | Muncul di modal keputusan aplikasi |
| 11 | Siapa yang bikin split | Klaim di proposal |

Sisanya boleh menyusul, tapi lima ini tidak.

---

## Kalimat pembuka yang disarankan

> Wiq, saya mau pastiin beberapa hal soal dataset yang kamu kasih, karena saya
> sudah bangun di atasnya dan sekarang proposalnya sudah saya kirim ke Bu
> Dhanny. Ada beberapa yang cuma kamu yang bisa jawab. Saya list ya, jawab
> sebisanya aja, kalau belum tahu bilang belum tahu — jangan ditebak, nanti
> saya tulis apa adanya di laporan.
