# Tutorial Demo QC Inspeksi — Untuk Pemula

Panduan langkah demi langkah untuk orang yang **belum pernah** menjalankan kode.
Tidak ada yang perlu diketik. Cukup klik.

Waktu persiapan: ±1 menit. Waktu demo: ±3 menit.

---

## Sebelum mulai — tiga hal yang perlu Anda tahu

1. Semua program dan data **sudah ada**. Anda tidak menulis atau mengubah apa pun.
2. Yang muncul di layar adalah **label asli dari dataset**, BUKAN hasil prediksi
   model. Modelnya masih diperbaiki. Ini wajib Anda sebut saat presentasi.
3. Ada satu tombol untuk mulai: **`DEMO.bat`**.

---

## Langkah 1 — Buka foldernya

1. Buka **File Explorer** (ikon folder kuning di taskbar).
2. Masuk ke folder:

```
C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team
```

3. Di dalam folder itu, cari file bernama **`DEMO`** dengan ikon roda gigi
   (itu `DEMO.bat`).

> Kalau Windows menyembunyikan ekstensi, namanya hanya tampil **`DEMO`**. Itu file yang benar.

---

## Langkah 2 — Jalankan demo (klik dua kali)

1. **Klik dua kali** file `DEMO`.
2. Muncul jendela hitam berisi tulisan:

```
============================================================
  DEMO QC INSPEKSI - MODE REPLAY GROUND TRUTH
============================================================

  Label yang ditampilkan = LABEL ASLI dataset.
  Bukan prediksi model.

  Setelah muncul "Application startup complete",
  buka browser ke:  http://127.0.0.1:8012
```

3. Tunggu sampai muncul dua baris ini:

```
QC app @ http://localhost:8012  (mode=ground_truth)
INFO:     Application startup complete.
```

**Kalau dua baris itu sudah muncul, program siap.**

> **PENTING:** jangan tutup jendela hitam ini selama demo. Menutupnya = mematikan program.

> Kalau Windows menanyakan izin atau menampilkan peringatan biru, klik
> **"More info" → "Run anyway"**. Itu normal untuk file `.bat` buatan sendiri.

---

## Langkah 3 — Buka aplikasinya

1. Buka **Chrome** atau **Edge**.
2. Klik bilah alamat di atas, ketik:

```
http://127.0.0.1:8012
```

3. Tekan **Enter**.

Muncul layar gelap bertuliskan **"QC Inspeksi - PLASTIC GEAR A-12"**.

Perhatikan **sisi kiri bawah**: ada kotak bertanda **MODE DEMO** dan deretan
tombol kelas:

- Short Shot
- Flash
- OK (tidak cacat)
- Filter Media Over
- Minus Collar

**Kalau kotak MODE DEMO tidak terlihat, jangan lanjut** — lihat bagian
"Kalau ada masalah" di bawah.

---

## Langkah 4 — Demo 1: cacat KRITIS (Short Shot)

1. Klik tombol **Short Shot**.
2. Muncul 3 gambar kecil di bawahnya. **Klik gambar pertama.**
3. Muncul kotak besar di tengah layar. Isinya:
   - Tulisan besar **NG** berwarna merah → keputusan **REJECT**
   - Skor **49/100**
   - Tabel: **Short Shot** | Dimensional | **KRITIS** | 2.40% |
     **REWORK / SCRAP**
4. Klik **X** (pojok kanan atas) untuk menutup.

**Kalimat yang bisa Anda ucapkan:**
> "Cacat kritis langsung ditolak. Yang menentukan keputusan dan tindakannya
> adalah rule engine, bukan tebakan."

---

## Langkah 5 — Demo 2: cacat MAYOR (Flash)

1. Klik tombol **Flash** → klik gambar pertama.
2. Yang muncul:
   - Tulisan **REVIEW** → perlu dicek manusia
   - Skor **69/100**
   - Tabel: **Flash** | **MAYOR** | **CEK MANUAL – inspektur verifikasi**

**Poin yang bisa disampaikan:**
> "Mayor tidak langsung dibuang, tapi diserahkan ke inspektur manusia."

Tutup kotaknya.

---

## Langkah 6 — Demo 3: cacat MAYOR kedua (Filter Media Over)

1. Klik tombol **Filter Media Over** → klik gambar pertama.
2. Yang muncul:
   - Tulisan **REVIEW** → perlu dicek manusia
   - Skor **69/100**
   - Tabel: **Filter Media Over** | **MAYOR** | **CEK MANUAL – inspektur verifikasi**

**Poin yang bisa disampaikan:**
> "Mayor tidak langsung dibuang, tapi diserahkan ke inspektur manusia.
> Dua kelas mayor (Flash dan Filter Media Over) diperlakukan sama,
> karena bobot severity-nya sama."

Tutup kotaknya.

---

## Langkah 7 — Demo 4: part bagus (OK)

1. Klik tombol **OK (tidak cacat)** → klik gambar pertama.
2. Yang muncul: **PASS**, skor **100/100**, dan tulisan
   "Tidak ada cacat terdeteksi". Tidak ada kotak merah di gambar.

---

## Langkah 8 — Tunjukkan dashboard (bukti hasil scanning)

Sisi kiri layar ada angka **TOTAL / OK / NG** dan **LAST NG TIME**. Angka ini
sudah bertambah dari klik-klik tadi. Coba **refresh** halaman (tekan `F5`) —
angkanya **tidak kembali ke nol**, karena dibaca dari database.

Sekarang klik tombol **DASHBOARD** di kanan atas. Tab baru terbuka berisi:

| Bagian | Isinya |
|---|---|
| Kartu atas | Total inspeksi, NG, OK, NG rate, inspeksi hari ini |
| Riwayat inspeksi | 20 kejadian terakhir: waktu, verdict, skor, jenis cacat, **sumber** |
| Jenis cacat | Bar jumlah per jenis cacat |
| Pilihan atas kanan | Jendela waktu (hari ini / 7 / 30 / 90 hari) dan **filter sumber** |
| Tombol **Ekspor CSV** | Unduh semua riwayat sebagai berkas Excel/CSV |

Yang perlu Anda tunjukkan ke penguji:

1. Baris di kolom **Sumber** tertulis **"demo (label asli)"** — bukan "model".
   Ini sengaja: label dari dataset, jadi angkanya jujur.
2. Ada **banner kuning** yang menyatakan berapa baris demo dan berapa baris
   model asli.
3. Ganti filter sumber ke **"Hanya model asli (audit)"** → hasilnya **0**.
   Katakan apa adanya: *"model belum dipakai, jadi belum ada data model."*
4. Klik **Ekspor CSV** → buka dengan Excel → datanya sama dengan yang di layar.

> Jangan bilang "dashboard ini membuktikan akurasi model". Dashboard ini
> membuktikan **sistem mencatat dan melaporkan setiap inspeksi**. Akurasi model
> dibuktikan di laporan terpisah, dan itu belum bisa diklaim sampai checkpoint
> dilatih ulang.

---

## Kalau ada masalah

| Yang terjadi | Artinya | Yang harus dilakukan |
|---|---|---|
| Jendela hitam langsung menutup | File tidak dijalankan dari foldernya | Ulangi Langkah 1. Pastikan `DEMO.bat` ada di folder yang sama dengan folder `.venv` |
| Muncul `[GAGAL] .venv\Scripts\python.exe tidak ditemukan` | Foldernya salah | Anda membuka folder lain. Cari folder `capstone-qc-team` yang benar |
| Browser: "This site can't be reached" | Program belum jalan / jendela hitam tertutup | Kembali ke Langkah 2, jalankan lagi, lalu muat ulang browser |
| Kotak MODE DEMO tidak muncul | Halaman terbuka sebelum program siap | Tekan **F5** di browser. Kalau tetap tidak ada, tutup jendela hitam, ulangi Langkah 2 |
| Gambar kecil tidak muncul | Koneksi lambat sesaat | Klik tombol kelas lain, lalu klik kelas pertama lagi |
| Tulisan merah panjang di jendela hitam | Ada komponen yang belum terpasang | **Jangan lanjut.** Catat pesannya, minta bantuan yang menyiapkan proyek |

---

## Yang TIDAK boleh dikatakan saat demo

| Jangan bilang | Alasannya |
|---|---|
| "Model mendeteksi cacat ini" | Yang dipakai label asli dataset, bukan model |
| "Confidence-nya 100%" | Di layar sengaja ditulis **`-`** (strip), bukan angka |
| "Angka ini hasil prediksi AI" | Angka ini hasil rule engine dari label asli |

**Kalimat aman (hafalkan ini):**
> "Label di demo ini adalah label asli dari dataset. Verdict dan tindakannya
> dihitung oleh rule engine yang sama yang akan dipakai di sistem final.
> Model sedang dalam perbaikan."

Kalau ditanya **"jadi modelnya sudah jalan?"** jawab:
> "Belum. Checkpoint modelnya masih bermasalah — selalu memprediksi satu kelas
> dan hanya mencakup 3 dari 4 kelas. Yang sudah jalan: rule engine, taksonomi,
> alur kiosk, dan dashboard. Yang menunggu: latih ulang model 4 kelas."

---

## Cara mematikan setelah demo

1. Kembali ke **jendela hitam**.
2. Tekan **Ctrl** dan **C** bersamaan.
3. Kalau ditanya `Terminate batch job (Y/N)?`, ketik **Y** lalu **Enter**.
4. Tutup jendelanya.

---

## Ringkasan satu halaman (untuk ditempel di meja)

| Urutan | Klik | Hasil | Yang dikatakan |
|---|---|---|---|
| 1 | Short Shot → gambar 1 | REJECT, 49, KRITIS | "Kritis langsung ditolak, rework/scrap" |
| 2 | Flash → gambar 1 | REVIEW, 69, MAYOR | "Mayor ke inspektur manusia" |
| 3 | Filter Media Over → gambar 1 | REVIEW, 69, MAYOR | "Mayor ke inspektur manusia" |
| 4 | OK → gambar 1 | ACCEPT, 100 | "Part bagus lolos bersih" |
| 5 | Tutup kotak | Dashboard bertambah | "Semua inspeksi tercatat" |

Tutup dengan kalimat aman di atas. Selesai.

---

## Informasi teknis (untuk dosen/penguji yang paham kode)

- `DEMO.bat` menjalankan: `set GT_MODE=1` + `set PORT=8012` lalu
  `.venv\Scripts\python.exe app\server.py`.
- Kalau mau lewat terminal, sintaks Windows (cmd) adalah tiga baris terpisah:
  ```
  set GT_MODE=1
  set PORT=8012
  .venv\Scripts\python.exe app\server.py
  ```
  (Sintaks `GT_MODE=1 PORT=8012 ...` hanya berlaku di bash/Linux, tidak di cmd.)
- Payload API menandai dirinya jujur: `source: "ground_truth"`, `mock: false`,
  `confidence_display: null`, `area_source: "estimasi_tampilan"`.
- `/api/health` melaporkan `gt_mode: true`, `mode: "ground_truth"`,
  `model_state: "not_used_ground_truth"` — model memang tidak dipakai.
- Store mencatat `source="gt_demo"` sehingga bisa disaring dari audit model.
- Dataset: 920 foto (`RAW_IMAGE_PARTS/PARTS/PART UPPR-CVR LWR-CVR/`), 555 NG + 365 OK.
- Hasil terverifikasi semua kelas: short_shot REJECT 49, minus_collar REJECT 49,
  flash REVIEW 69, filter_media_over REVIEW 69,
  OK ACCEPT 100.
- Model asli belum dipakai: `models/dinov2_semi_10shot_s42.pt` degenerate
  (selalu Background, `boxes=[]`), `torch` belum terpasang di `.venv`.
- RAG belum tersambung ke `app/server.py`; `data/knowledge/*.md` masih `<!-- TODO -->`.
- Bounding box adalah estimasi tampilan, bukan deteksi — dataset hanya punya
  label tingkat gambar.
