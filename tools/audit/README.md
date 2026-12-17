# Audit checkpoint UNet scratch 10-shot (Rifan)

Tanggal: 5 Des 2026. Bukti empiris, bukan asumsi dari nama file.
Catatan lengkap: `docs/audit_unet_scratch_10shot.md`.

## Cara pakai (CPU, tanpa GPU, tanpa dataset test)

Butuh: torch, opencv-python, numpy.

```
python tools/audit/probe_ckpt.py       # isi .pt: 118 tensor, arsitektur StandardUNet(4)
python tools/audit/probe_final.py      # bukti bug metrik + spot check citra RAW
python tools/audit/probe_real.py       # forward 5 citra per kelas dari RAW_IMAGE_PARTS
python tools/audit/probe_uppr_ok.py    # forward 6 citra OK part UPPR-CVR
```

Semua skrip import `unet_ref.py` (arsitektur StandardUNet yang key-nya cocok
118/118 strict dengan checkpoint).

Catatan: path checkpoint (`C:\Users\MyBook Hype\Downloads\unet_scratch_10shot_s42.pt`)
dan folder RAW_IMAGE_PARTS masih path absolut. Kalau pindah mesin, ubah dua path
di bagian atas tiap skrip.

## Hasil singkat

- Model memprediksi 100% Background di semua input: 48 citra asli + 6 sintetis.
- Skor mIoU 0.8812 di notebook naik karena bug: kelas absen diberi IoU = 1.0
  (`compute_image_metrics` notebook, `else 1.0`). Prediksi kosong vs GT Flash
  menghasilkan mIoU 0.7445.
- Pola 0.750000 identik di tabel rekap (IoU_FB, IoU_MC) = tanda tangan bug itu.
- 1-shot "Identik" (p=1.0) konsisten: kedua varian cuma memprediksi Background.
- Dampak: UNet scratch tidak bisa dipakai sebagai baseline di dashboard; adapter
  mask->box belum berguna sampai Rifan mengirim checkpoint yang benar.

## DINOv2 semi 10-shot (6 Des 2026)

`dinov2_semi_10shot_s42.pt` juga **kolaps ke Background** — sama seperti UNet.
Bukti lengkap: `docs/audit_dinov2_semi_10shot.md`. Skrip:

```
python tools/audit/probe_dino.py         # isi .pt: 291 tensor, ViT-S/14 + U-Net head
python tools/audit/probe_dino_synth.py   # 6 input sintetis -> 100% BG
python tools/audit/probe_dino_real.py 3  # 8 folder RAW -> ~100% BG
python tools/audit/probe_dino_diag.py    # fitur decoder berisi, seg_head datar
python tools/audit/probe_dino_wiring.py  # 24 varian wiring -> tak ada yang diskriminatif
```

Arsitektur direkonstruksi di `src/ml/dinov2_seg.py` (load `strict=True` 0/0),
adapter mask→box di `src/ml/infer.py`, sudah dipasang sebagai model utama
`/api/detect` (bukan 501 lagi). Begitu checkpoint sehat masuk, output langsung
nyata — nol ubah UI.
