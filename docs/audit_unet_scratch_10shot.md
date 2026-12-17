# Audit Checkpoint UNet Scratch 10-shot — 5 Des 2026

**Pemicu:** Rifan mengirim `unet_scratch_10shot_s42.pt` (124 MB) sebagai bukti
model. Diperiksa langsung dengan PyTorch, bukan dibaca dari nama file.

**Status:** checkpoint TIDAK LAYAK dipakai sebagai baseline maupun sebagai sumber
data dashboard. Ditahan sampai Rifan mengirim ulang.

---

## 1. Isi checkpoint

| Aspek | Hasil |
|-------|-------|
| Tipe objek | `collections.OrderedDict` (bobot polos) |
| Jumlah tensor | 118 |
| Total param | 31.037.828 |
| Arsitektur | `StandardUNet(num_classes=4)` — cocok `strict=True` 118/118 key |
| Metadata training | **tidak ada** — tanpa optimizer, epoch, args, metrics |
| Benchmark notebook | UNet_From_Scratch 31.038M, 4.15 FPS → cocok |

Kelas: 0 Background, 1 Short_Mold, 2 Flash, 3 Minus_Collar (tanpa silver_streak,
tanpa filter_media_over).

## 2. Uji forward pass

Resolusi 896x504, normalisasi ImageNet, `model.eval()`.

| Input | Piksel prediksi Background |
|-------|----------------------------|
| zeros | 100.00% |
| gray 0.5 | 100.00% |
| noise | 100.00% |
| blob terang | 100.00% |
| blob gelap | 100.00% |
| garis vertikal | 100.00% |

48 citra asli `RAW_IMAGE_PARTS` (Flash, Minus Collar, Short Mold, OK):
**semua 100% Background**. Defect-area tertinggi 0.18%.

Model tidak pernah mengeluarkan satu piksel cacat pun.

## 3. Akar masalah skor 0.8812 (bug metrik)

`compute_image_metrics` di notebook:

```python
ious[c] = (tp / denom_iou) if denom_iou > 0 else 1.0
```

Kelas yang absen di prediksi DAN di GT diberi IoU = **1.0**, bukan di-skip.

Reproduksi: prediksi kosong (semua Background) vs GT berisi Flash → mIoU 0.7445.

Bukti di tabel rekap notebook: `IoU_FB = 0.750000` dan `IoU_MC = 0.750000` persis
sama di 1-shot, 5-shot, dan 10-shot, di dua model berbeda. Konstanta
(1.0+1.0+1.0+0.0)/4 = 0.75, bukan hasil belajar.

Satu-satunya angka jujur: 10 citra Flash yang GT-nya berisi Flash → IoU 0.0.

## 4. Temuan pendukung

- **1-shot "Identik"** (p=1.0000, metode "Identik", diff 0.0000): konsisten dengan
  dua varian yang sama-sama hanya memprediksi Background.
- **Tau sensitivity**: accepted_pixel_ratio 0.0033 → hanya 0.33% piksel lolos
  pseudo-label, sudah di tahap teacher.
- **Dice dilewati** bila `t_c.sum() == 0` (notebook baris 552) → batch tanpa Flash
  tidak menyumbang loss Dice Flash sama sekali.
- **Train vs eval beda**: selisih logit maksimum 14.6 → BatchNorm running stats
  tidak stabil; checkpoint sangat sensitif ke mode, resolusi, dan batch size.

## 5. Dampak ke peran UI/UX (Sukma)

1. Adapter `mask → {cls, confidence, area_pct, bbox} → decide()` boleh ditulis
   sekarang, tapi dashboard akan selalu menampilkan PASS.
2. UNet scratch **tidak boleh** ditampilkan sebagai baseline 0.69 di dashboard —
   angka itu artefak, bukan performa.
3. Bahan Bab IV (jujur, justru memperkuat): audit metrik, aturan kelas-absent,
   model baseline memprediksi background seragam.

## 6. Yang harus diminta ke Rifan

- Checkpoint yang benar: `.pt` dengan `model_state_dict` + `optimizer` + `epoch`
  + `args` + metrics, atau minimal checkpoint yang menghasilkan prediksi non-kosong.
- Sel evaluasi tambahan yang menyimpan prediksi per citra:
  `{"filename", "gt_class", "pred_class", "pred_conf", "pred_area_pct"}`
- Konfirmasi apakah `unet_scratch_10shot_s42.pt` memang file final atau file gagal.

## 7. Reproduksi

Skrip di `tools/audit/` (lihat README-nya). Semua jalan di CPU, tanpa GPU,
tanpa dataset test.

## 8. Catatan pribadi (Hangger Sukma) — jangan dihapus

Ini bukan tulisan dosen, ini catatan kerja sama siapa. Bahasa santai, intinya:
model yang dikirim itu kosong. Dites langsung di laptop, tanpa data test pun
kelihatan.

Yang perlu diingat waktu bimbingan:
- Angka 0.75 yang muncul berkali-kali itu bukan kebetulan, itu rumus.
  Jangan percaya angka sebelum cek `else 1.0` di metric.
- Kalau ditanya "kenapa kamu yakin?", tidak perlu teori. Buka terminal, jalankan
  `probe_final.py`, tunjuk hasilnya: prediksi kosong dapat mIoU 0.7445.
- Jangan ikut mengerjakan model. Tugas tetap UI/UX + olah data + Bab I-III.
  Yang perlu dilakukan cuma: tulis temuan ini di bagian keterbatasan, dan minta
  Rifan kirim ulang.
- Deadline 15 Des tetap jalan. Audit ini tidak menambah kerjaan, justru
  menghapus kerjaan yang salah (dashboard dari angka palsu = bikin ulang).

Rencana kalau nanti dilanjut:
1. Adapter mask→box ditulis dulu, pakai dummy payload dari CSV metrik.
2. Begitu checkpoint sehat masuk, tinggal tukar sumber data.
3. Nol ubah UI.
