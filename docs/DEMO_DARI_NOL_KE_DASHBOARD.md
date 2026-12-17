# Demo Dari Nol Sampai Dashboard

Panduan ini mengarahkan Anda **dari komputer mati sampai dashboard berisi angka**,
memakai model yang benar-benar ada di folder `models/`.

---

## Ringkasan: apa yang Anda punya dan apa yang tidak

| Model | Berkas | Bisa dipakai? | Kenapa |
|---|---|---|---|
| DINOv2 semi-supervised | `models/dinov2_semi_10shot_s42.pt` (121 MB) | **Bisa dijalankan**, tapi hasilnya salah | Head segmentasi kolaps — memprediksi Background 100% di semua foto. Terbukti: foto NG dan foto OK menghasilkan payload **identik** (ACCEPT 100, 0 box). |
| UNet scratch | `models/unet_scratch_10shot_s42.pt` (119 MB) | **Tidak bisa dijalankan** | Repo tidak punya kelas arsitektur UNet-nya. Bobot ada, kode tidak. Sama-sama kolaps (lihat `docs/audit_unet_scratch_10shot.md`). |

Jadi **ada tiga jalur demo**, dan Anda harus memilih sadar:

| Jalur | Yang membuktikan | Butuh | Jujur? |
|---|---|---|---|
| **A. Jalur model** | Pipeline nyata: foto → checkpoint → segmen → rule engine → DB → dashboard | torch (~500 MB) | Jujur, tapi hasilnya "semua lolos". Bisa Anda tunjukkan **sebagai bukti bug**, bukan bukti kualitas. |
| **B. Jalur label asli** | Sistem mencatat & melaporkan inspeksi dengan benar, angka sesuai label QC asli | tidak ada | Jujur, asal selalu disebut "label asli, bukan prediksi model". |
| **C. Gabungan** | Keduanya berjalan di dashboard yang sama, dan Anda tunjukkan bahwa angkanya **berbeda** | torch | Paling kuat — inilah yang saya sarankan. |

> **Kesalahan yang paling berbahaya:** menjalankan jalur A lalu bilang "model kami
> akurat, semua part lolos". Itu bohong. Model yang tidak pernah menemukan cacat
> bukan model yang bagus.

---

## Bagian 0 — Persiapan sekali saja

### 0.1 Pastikan Python & pustaka siap

Folder `.venv` sudah ada. Cek dengan membuka **Command Prompt** di folder project,
lalu ketik:

```
.venv\Scripts\python.exe -c "import fastapi, cv2; print('siap')"
```

Kalau muncul `siap`, lanjut. Kalau error, jalankan:

```
.venv\Scripts\pip.exe install fastapi uvicorn python-multipart opencv-python-headless numpy pillow
```

### 0.2 Pasang torch (hanya kalau mau Jalur A/C)

Torch hanya perlu untuk menjalankan checkpoint. Unduhannya besar (~500 MB CPU),
sekali saja:

```
.venv\Scripts\pip.exe install torch --index-url https://download.pytorch.org/whl/cpu
```

Cek berhasil:

```
.venv\Scripts\python.exe -c "import torch; print('torch', torch.__version__)"
```

Harus muncul misalnya `torch 2.15.0+cpu`. Kalau muncul
`ModuleNotFoundError: No module named 'torch.torch_version'`, instalasinya
terpotong — ulangi perintah di atas.

### 0.3 Kosongkan database (mulai dari nol)

```
.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('app/data/qc.db'); c.execute('delete from defects'); c.execute('delete from detections'); c.commit(); print('database kosong')"
```

---

## Bagian 1 — Jalankan model dan buktikan hasilnya

Ini bagian yang **tidak boleh dilewati**. Anda harus melihat sendiri apa yang
model lakukan sebelum menjelaskannya ke orang lain.

### 1.1 Scan 40 foto dengan model

```
.venv\Scripts\python.exe tools\scan_batch.py --mode model --n 40
```

Perintah ini mengambil 20 foto NG dan 20 foto OK dari dataset asli, menjalankan
checkpoint sungguhan pada masing-masing, mencatat hasilnya ke database, lalu
mencetak ringkasan. Di CPU butuh sekitar **1–3 menit** (model 121 MB, resolusi
518×518, tanpa GPU).

### 1.2 Baca hasilnya dengan benar

Yang akan Anda lihat kira-kira begini:

```
| | Prediksi NG | Prediksi OK |
|---|---|---|
| **Asli NG** | TP 0 | FN 20 |
| **Asli OK** | FP 0 | TN 20 |

- Akurasi: **50.0%**
- Recall (NG tertangkap): **0.0%**
```

**Cara membacanya — hafalkan ini:**

- **Recall 0%** artinya dari 20 part cacat, **tidak satu pun** terdeteksi.
- **Akurasi 50%** bukan "setengah benar". Model menjawab "OK" untuk **semua**
  foto. Karena dataset separuhnya memang OK, angkanya jadi 50%. Kalau datasetnya
  90% OK, akurasinya akan terlihat 90% — padahal modelnya sama-sama buta.
- Ini disebut **degenerate classifier**: model yang selalu menebak satu kelas.

Ini bukan kegagalan demo Anda. Ini **temuan**. Dan temuan ini yang membuat
laporan Anda bisa dipertanggungjawabkan.

### 1.3 Lihat sendiri bukti yang paling meyakinkan

Jalankan dua foto NG yang berbeda dan bandingkan hasilnya:

```
.venv\Scripts\python.exe -c "import sys,cv2,json; sys.path.insert(0,'src'); sys.path.insert(0,'.'); from app.model.predictor import Predictor; p=Predictor(mock=False); import glob; f=sorted(glob.glob('RAW_IMAGE_PARTS/PARTS/PART UPPR-CVR LWR-CVR/NG - SHORT MOLD/*.jpg'))[:2]; [print(x.split(chr(92))[-1], p.predict_bgr(cv2.imread(x))['verdict']) for x in f]"
```

Dua foto cacat **berbeda** menghasilkan verdict **identik**. Itu bukti model tidak
melihat apa pun.

---

## Bagian 2 — Nyalakan aplikasi

### 2.1 Mode model (untuk Jalur A)

Buat berkas baru bernama `DEMO_MODEL.bat` di folder project, isinya:

```bat
@echo off
cd /d "%~dp0"
echo ============================================
echo   DEMO QC - MODE MODEL (DINOv2)
echo   PERINGATAN: checkpoint ini degenerate.
echo   Semua foto akan lolos. Itu temuannya.
echo ============================================
set PORT=8014
".venv\Scripts\python.exe" app\server.py
pause
```

Klik dua kali. Tunggu sampai muncul `Application startup complete`
(pertama kali bisa 30–60 detik karena memuat bobot).

### 2.2 Mode label asli (untuk Jalur B)

Klik dua kali `DEMO.bat` yang sudah ada. Berjalan di port 8012.

### 2.3 Cek aplikasi hidup

Buka browser:

- Mode model: `http://127.0.0.1:8014`
- Mode label asli: `http://127.0.0.1:8012`

**Yang harus Anda lihat di mode model:** banner merah **"⚠ MODEL BERMASALAH"**
di bawah area kamera, dengan teks bahwa model selalu memprediksi Background dan
verdict di layar tidak mencerminkan kondisi part.

Kalau banner itu **tidak** muncul di mode model, jangan lanjut demo — berarti
server yang hidup bukan `DEMO_MODEL.bat`. Cek dengan membuka
`http://127.0.0.1:8014/api/health`; `model_state` harus `ready_degenerate`.

---

## Bagian 3 — Dari scanning ke dashboard

### 3.1 Jalur A: scan lewat aplikasi

1. Di kiosk, klik **UPLOAD** (atau tombol kamera).
2. Pilih satu foto dari
   `RAW_IMAGE_PARTS\PARTS\PART UPPR-CVR LWR-CVR\NG - SHORT MOLD\`.
3. Tunggu hasil. Yang muncul: **ACCEPT / 100 / tidak ada cacat**.
4. Ulangi dengan foto dari folder `OK\`.

**Dua-duanya ACCEPT.** Itulah inti yang harus Anda katakan.

### 3.2 Jalur B: scan lewat panel demo

1. Panel **MODE DEMO** di kiri menampilkan 4 kelas + OK.
2. Klik **Short Shot** → pilih sampel → verdict **REJECT 49**.
3. Klik **OK** → pilih sampel → verdict **ACCEPT 100**.
4. Perhatikan kolom confidence bertulis **"-"** — bukan 100%. Karena ini label,
   bukan prediksi.

### 3.3 Buka dashboard

Klik tombol **DASHBOARD** di kanan atas kiosk (atau buka
`http://127.0.0.1:8014/dashboard`).

Yang harus Anda tunjukkan, berurutan:

**a. Kartu angka di atas** — total inspeksi, NG, OK, NG rate, inspeksi hari ini.

**b. Kolom "Sumber" di tabel riwayat.** Inilah bukti kejujuran:
- `model` = hasil checkpoint sungguhan
- `demo (label asli)` = label dataset, bukan model

**c. Banner kuning.** Isinya memberi tahu berapa baris dari masing-masing sumber.

**d. Filter "Hanya model asli (audit)".** Pilih ini → dashboard hanya menampilkan
hasil checkpoint. Inilah angka yang boleh Anda klaim sebagai kinerja model.

**e. Tombol Ekspor CSV.** Klik → buka dengan Excel → datanya sama dengan layar.

### 3.4 Angka yang harus cocok

Setelah scan 40 foto di Bagian 1.1, filter **"Hanya model asli (audit)"** harus
menampilkan **40 baris**, semuanya ACCEPT. Kalau tidak cocok, jangan lanjut —
ada yang salah.

---

## Bagian 4 — Urutan bicara saat demo (10 menit)

| Menit | Yang Anda lakukan | Yang Anda katakan |
|---|---|---|
| 0–1 | Tunjukkan dataset: 920 foto, 555 NG, 365 OK | "Ini data asli dari lini produksi." |
| 1–3 | Jalankan `scan_batch.py --mode model --n 40` | "Saya jalankan model sungguhan pada 40 foto." |
| 3–4 | Tunjukkan recall 0% | "Model tidak menemukan satu cacat pun. Ini bug, bukan hasil bagus." |
| 4–5 | Tunjukkan dua foto NG → verdict identik | "Model tidak membedakan keduanya." |
| 5–6 | Buka kode `seg_head` / tunjukkan audit | "Penyebabnya head segmentasi kolaps ke Background." |
| 6–8 | Jalankan `scan_batch.py --mode gt --n 200` | "Sekarang saya jalankan sistem yang sama dengan label QC asli, untuk membuktikan pencatatan dan pelaporannya benar." |
| 8–10 | Buka dashboard, tunjukkan kolom Sumber + filter audit | "Dua sumber data dipisah. Yang bisa diklaim hanya baris 'model'." |
| 10 | Tutup | "Yang dibutuhkan: checkpoint dilatih ulang 4 kelas. Pipeline-nya sudah siap." |

---

## Bagian 5 — Kalau ada masalah

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| `ModuleNotFoundError: torch` | torch belum dipasang | Bagian 0.2 |
| `No module named 'torch.torch_version'` | instalasi terpotong | ulangi perintah pip, tunggu sampai selesai |
| `Address already in use` | port dipakai proses lain | ganti `set PORT=` di `.bat` |
| Scan sangat lambat | CPU, tanpa GPU | turunkan `--n`, atau pakai `size=224` |
| `/dashboard` 404 | server versi lama | restart `.bat` |
| Dashboard kosong | belum ada scan | jalankan Bagian 1.1 dulu |
| Semua baris "demo (label asli)" padahal mau mode model | `.bat` yang dipakai `DEMO.bat` | pakai `DEMO_MODEL.bat` |

---

## Yang TIDAK boleh dikatakan

- ❌ "Model mendeteksi semua part sebagai OK karena kualitasnya bagus."
- ❌ "Akurasi model 50%." → Itu bukan akurasi, itu tebakan konstan.
- ❌ "Dashboard ini membuktikan model kami bekerja."
- ❌ "UNet juga sudah kami uji." → Bobotnya ada, tapi kodenya tidak; yang sudah
  diaudit hanya laporannya.

## Yang BOLEH dikatakan

- ✅ "Pipeline dari foto sampai dashboard sudah berjalan end-to-end."
- ✅ "Checkpoint saat ini degenerate — recall 0%. Sudah saya buktikan dan audit."
- ✅ "Pencatatan, verdict rule engine, dan pelaporan sudah benar dan teruji."
- ✅ "Begitu checkpoint dilatih ulang, tidak ada kode yang perlu diubah —
  cukup ganti berkas `.pt`."
