# Panduan Demo Aplikasi Web QC Inspeksi

Satu file untuk siapa pun yang akan menjelaskan aplikasi saat demo.
Isi: komposisi sistem, alur demo langkah demi langkah, arti tiap elemen di
layar, dan jawaban siap pakai untuk pertanyaan penguji.

Dokumen ini mengikuti kode aktual, bukan rencana. Kalau ada beda antara
dokumen dan layar, percaya layar lalu perbaiki dokumennya.

---

## 1. APA YANG SEDANG DILIHAT ORANG

Satu server web (`app/server.py`) menyajikan dua halaman:

| Halaman | Alamat | Fungsi |
|---|---|---|
| Kiosk inspeksi | `http://127.0.0.1:8012/` | Operator memeriksa part: kamera live atau upload gambar |
| Dashboard | `http://127.0.0.1:8012/dashboard` | Rekap hasil, riwayat, jenis cacat, ekspor CSV |

Keduanya statis (HTML/CSS/JS tanpa framework, tanpa build step) dan dilayani
oleh proses FastAPI yang sama dengan model. Tidak ada layanan terpisah.

Tiga lapisan yang perlu disebut saat menjelaskan:

1. **Tampilan** (`app/frontend/`): hanya menampilkan. Tidak tahu apa-apa soal model.
2. **Model** (`app/model/predictor.py`): mengubah gambar jadi daftar kotak cacat.
3. **Aturan keputusan** (`src/shared/constants.py`): mengubah kotak cacat jadi
   verdict ACCEPT / REVIEW / REJECT plus skor dan alasannya.

Lapisan 2 dan 3 sengaja dipisah: model boleh salah, tapi keputusan buang/lolos
dihitung oleh aturan tertulis yang bisa diperiksa manusia.

---

## 2. CARA MENJALANKAN (SAAT DEMO)

Klik dua kali `DEMO.bat` di folder proyek.

- Server jalan di belakang tanpa jendela hitam (`pythonw.exe`).
- Skrip menunggu `/api/health` menjawab, baru browser terbuka sendiri.
- Tunggu 10-30 detik: model/checkpoint butuh waktu dimuat.
- Mematikan: klik dua kali `STOP_DEMO.bat`.

`DEMO.bat` menyalakan `GT_MODE=1`, yaitu mode replay label asli dataset.
Ini hal yang WAJIB disebut kalau penguji bertanya (lihat bagian 6).

---

## 3. KOMPOSISI HALAMAN KIOSK (`/`)

Dari atas ke bawah:

- **Header**: nama part (`PLASTIC GEAR A-12`), badge status (`RUNNING`),
  tombol `KETERANGAN`, tombol `DASHBOARD`.
- **Panel kamera**: video live, chip status (`LIVE CAM`, `PASS`, `DETEKSI OK`),
  dan lapisan kotak cacat di atas video.
- **Kartu statistik**: `TOTAL`, `OK`, `NG` untuk sesi yang sedang berjalan.
- **Kartu LAST NG TIME**: jam dan jenis cacat NG terakhir.
- **Tombol kontrol**: `START`, `STOP`, `RESET`, `UPLOAD`.
- **Panel MODE DEMO**: hanya muncul saat `GT_MODE=1`. Berisi tombol per kelas
  cacat dan 3 contoh gambar asli dataset per kelas.
- **Footer**: `LINE 03`, `SHIFT A`, status koneksi (`SIAP`/terhubung), jam.
- **Modal KETERANGAN**: ringkasan verdict, confidence, jumlah cacat, dan tabel
  rincian cacat (nama, kategori, severity, luas %, confidence, aksi operator).

---

## 4. DUA JALUR PEMERIKSAAN

### A. Kamera live (WebSocket)

1. Tekan `START` -> browser minta izin kamera, lalu membuka WS ke `/ws`.
2. Frame diambil tiap ~300 ms, dikodekan base64, dikirim ke server.
3. Server mengecek dulu: ada part di depan kamera atau tidak. Caranya
   membandingkan piksel dengan warna latar (median tepi gambar). Kalau area
   part < 2%, inferensi dilewati dan balasannya `skip: "no_part"`.
4. Kalau ada part: model jalan -> daftar kotak cacat -> rule engine -> verdict.
5. Hasil dikirim balik, UI menggambar kotak dan memperbarui statistik.

### B. Upload gambar (REST)

1. Tekan `UPLOAD`, pilih file gambar.
2. Browser mengirim `POST /api/detect` (multipart).
3. Server mendekode gambar, menjalankan model pada sisi 518 px (lebih akurat),
   lalu mengembalikan payload yang sama dengan jalur kamera.
4. Hasil tampil dan tersimpan, modal KETERANGAN bisa dibuka.

Payload kedua jalur identik: `boxes`, `stats`, `verdict`, `infer_ms`.

---

## 5. ARTI TIAP ELEMEN HASIL

- **Kelas cacat** (4 kelas kontrak, satu sumber di `src/shared/constants.py`):

  | Kode | Kelas | Kategori | Severity |
  |---|---|---|---|
  | D1 | short_shot | Dimensional | kritis |
  | D2 | flash | Dimensional | mayor |
  | D3 | filter_media_over | Dimensional | mayor |
  | D4 | minus_collar | Dimensional | kritis |

- **Verdict**: `ACCEPT` (lolos), `REVIEW` (perlu dilihat manusia),
  `REJECT` (dibuang).
- **Skor 0-100**: `100 - Σ(bobot_severity x confidence) - min(coverage x 4, 30)`.
  Bobot: kritis 12, mayor 6, minor 2. Batas atas skor per verdict:
  REJECT <= 49, REVIEW <= 69, ACCEPT <= 89.
- **Aturan verdict** (berurutan):
  - ada cacat kritis -> REJECT
  - coverage >= 2% -> REJECT (cacat luas)
  - ada cacat mayor -> REVIEW
  - sisanya minor -> ACCEPT
- **coverage**: total luas cacat terhadap luas gambar (%).
- **rules[]**: alasan tertulis yang terbaca di modal. Ini yang membuat
  keputusan bisa dipertanggungjawabkan, bukan kotak hitam.
- **confidence**: keyakinan model per kotak (0-1).
- **infer_ms**: lama inferensi dalam milidetik.

---

## 6. BAGIAN PALING PENTING: MODE DEMO = LABEL ASLI

Saat demo dengan `DEMO.bat`, sistem TIDAK memakai prediksi model.
Sistem memutar label asli dari nama folder dataset (`RAW_IMAGE_PARTS/PARTS/`).

Yang ditandai di payload: `source: "ground_truth"`, `mock: false`.

Yang perlu dikatakan terang-terangan:
- Checkpoint `models/dinov2_semi_10shot_s42.pt` saat ini degenerate: model
  selalu menebak Background, sehingga semua part jadi ACCEPT. Buktinya ada di
  `docs/audit_dinov2_semi_10shot.md`.
- Karena itu demo memperlihatkan **alur QC** (gambar -> verdict -> skor ->
  alasan -> dashboard -> CSV), bukan akurasi model.
- Tidak ada satu angka pun yang diklaim sebagai prediksi model di mode ini.
  Dataset dilabeli per gambar, jadi `boxes` di mode GT sengaja kosong dan kotak
  yang digambar UI adalah kotak indikatif (`area_source: "estimasi_tampilan"`).
- Begitu checkpoint terlatih dipakai, jalur kode yang sama langsung memakai
  prediksi asli; tidak ada yang perlu diubah di UI.

Cara menjelaskannya dalam satu kalimat: "Yang didemokan hari ini adalah
sistemnya, dan labelnya label asli dataset — bukan output model."

---

## 7. DASHBOARD (`/dashboard`)

- Filter waktu: hari ini / 7 / 30 / 90 hari.
- Filter sumber: semua, hanya demo (`gt_demo`), hanya model asli (audit).
  Filter ini yang membuktikan data demo dan data model tidak dicampur.
- Kartu KPI, tabel riwayat inspeksi terbaru (waktu, verdict, skor, cacat,
  sumber), dan panel jenis cacat.
- Tombol `Ekspor CSV` -> `GET /api/export.csv`. File memakai BOM UTF-8 supaya
  langsung benar dibuka Excel Windows.
- Tombol `Kiosk` kembali ke halaman operator.

Data disimpan di SQLite `app/data/qc.db` (dua tabel: `detections`, `defects`).
Tanpa server basis data tambahan.

---

## 8. ALUR DEMO YANG DISARANKAN (5-8 MENIT)

1. Buka kiosk. Sebut judul part dan badge RUNNING.
2. Sebut mode demo: label asli dataset, bukan prediksi model. Jangan tunggu ditanya.
3. Pilih kelas `OK` di panel MODE DEMO -> verdict ACCEPT, skor 100.
4. Pilih kelas kritis (`short_shot` atau `minus_collar`) -> verdict REJECT.
5. Tekan `KETERANGAN` -> tunjukkan skor, aturan yang terpicu, tabel rincian.
   Ini titik kuat demo: keputusan bisa dijelaskan baris per baris.
6. Tutup modal. Tekan `UPLOAD`, unggah satu gambar, tunjukkan alur jalur kedua.
7. Buka `DASHBOARD` di tab baru. Ubah filter sumber ke `gt_demo`, lalu ke
   `Hanya model asli (audit)` dan tunjukkan datanya terpisah.
8. Tekan `Ekspor CSV`, buka di Excel kalau perlu.
9. Kalau ditanya kamera live: jelaskan jalur WebSocket dan gerbang "ada part".

Kalau waktu mepet, lewati langkah 6 dan 8.

---

## 9. PERTANYAAN PENGUJI DAN JAWABAN SINGKAT

**Arsitektur**
- Sistemnya apa? Satu proses FastAPI: menyajikan UI statis, REST untuk upload,
  WebSocket untuk kamera, dan menjalankan model di proses yang sama.
- Kenapa WebSocket untuk kamera? Kamera mengirim frame terus-menerus; satu
  koneksi dua arah lebih hemat daripada request berulang.
- Frontend pakai framework? Tidak. HTML/CSS/JS biasa, tanpa build step, jalan
  offline di jaringan lokal.
- Kenapa FastAPI? Dukungan WebSocket bawaan dan validasi tipe.

**Model**
- Modelnya apa? DINOv2-seg, segmentasi 4 kelas cacat + Background.
  Checkpoint `models/dinov2_semi_10shot_s42.pt` (baru mengenal 3 kelas:
  short_shot, flash, minus_collar).
- Kenapa semi-supervised 10-shot? Label mahal; backbone DINOv2 sudah
  terlatih self-supervised, fine-tune cukup dengan sedikit sampel per kelas.
- Kenapa segmentasi lalu jadi kotak? Bentuk cacat tidak beraturan; mask lebih
  tepat, lalu `mask_to_boxes` mengubahnya jadi kotak relatif 0-1 agar bisa
  digambar di ukuran layar apa pun.
- Ukuran input? 224 px untuk realtime (cepat, ~0.8 s/frame CPU 4 thread),
  518 px untuk upload (lebih akurat, ~5.1 s/frame). Bisa diatur lewat env.
- Dataset? 920 gambar: 555 NG (4 kelas) + 365 OK, satu part UPPR-CVR LWR-CVR.

**Keputusan dan skor**
- Verdict dari mana? Dari rule engine `decide()` di `src/shared/constants.py`,
  bukan dari model. Model hanya memberi kotak, confidence, dan luas.
- Rumus skor? Lihat bagian 5. Severity kritis 12, mayor 6, minor 2, ditambah
  penalti luas (maksimal 30).
- Kenapa tiga level, bukan OK/NG? Ada cacat minor yang masih layak lolos tapi
  perlu dilihat manusia; REVIEW memisahkan itu dari REJECT.
- Bisa dijelaskan ke penguji? Ya, tiap hasil membawa `rules[]` yang tertulis
  di modal KETERANGAN.

**Kejujuran hasil**
- Saat demo itu prediksi model? Bukan. `GT_MODE=1`: label asli dataset,
  ditandai `source: "ground_truth"`, `mock: false`.
- Kenapa tidak pakai model? Checkpoint saat ini degenerate (selalu Background).
  Terdokumentasi di `docs/audit_dinov2_semi_10shot.md`; endpoint health
  melaporkan `model_state: "ready_degenerate"` dan tidak mengaku siap.
- Bagaimana tahu degenerate? `is_known_degenerate()` menjalankan model pada
  citra hitam pekat dan putih pekat; kalau keduanya Background, berarti model
  buta. Bukan menebak dari nama file.
- Ada data palsu lain? `DEMO_MODE=1` (payload palsu) terpisah dan ditandai
  `mock: true`. Tidak dipakai di `DEMO.bat`.
- Akurasi model? Belum bisa diklaim sebelum checkpoint sehat. Yang tersedia:
  dokumen audit, bukan angka klaim.

**Operasional**
- Kenapa tidak ada jendela terminal? Server dijalankan `pythonw.exe` (tanpa
  console) dan browser dibuka otomatis setelah `/api/health` menjawab.
- Kenapa tunggu health dulu? Memuat model butuh 10-30 detik; tanpa menunggu,
  browser terbuka terlalu cepat dan halaman gagal dimuat.
- Bisa diakses dari perangkat lain di jaringan yang sama? Bisa, server
  mendengarkan di `0.0.0.0`. Tanpa login — dirancang untuk jaringan lokal.
- Bisa dijadikan .exe? Bisa secara teknis, tapi torch + checkpoint membuat
  paket ~1.5-2 GB dan rawan gagal memuat DLL di mesin lain. Untuk satu laptop
  demo, skrip .bat lebih andal.
- Kalau koneksi putus? UI menandai status koneksi di footer; WS otomatis
  dibuka ulang saat START ditekan lagi.
- Data hilang kalau server dimatikan? Tidak. Hasil tersimpan di
  `app/data/qc.db`.

**Batasan yang harus diakui**
- Belum ada autentikasi; CORS masih terbuka untuk pengembangan lokal.
- Performa realtime di CPU ~0.8 s/frame, bukan 30 fps. Demo memakai gerbang
  "ada part" supaya tidak membuang waktu inferensi saat kamera kosong.
- Semua angka akurasi menunggu checkpoint yang sehat.

---

## 10. RINGKASAN SATU KALIMAT

Aplikasi sudah lengkap ujung ke ujung — kamera/upload -> model -> aturan
keputusan -> verdict dan alasan -> dashboard -> CSV — dan bagian yang belum
adalah akurasi model; demo memakai label asli dataset dan itu disampaikan
terbuka.
