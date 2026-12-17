# Audit Checkpoint DINOv2 Semi-supervised 10-shot — 6 Des 2026

**Pemicu:** Rifan mengirim `models/dinov2_semi_10shot_s42.pt` (126 MB) sebagai
pengganti `unet_scratch_10shot_s42.pt` yang sudah diaudit kolaps. Diminta
dijadikan **model utama** `/api/detect`.

**Status:** checkpoint **TIDAK LAYAK dipakai sebagai model utama**. Sama seperti
UNet: memprediksi Background seragam, tak pernah mengeluarkan satu piksel cacat.
Integrasi backend (`src/ml/`) sudah siap dan benar — tinggal ganti file `.pt`
begitu Rifan mengirim checkpoint yang terlatih.

---

## 1. Isi checkpoint

| Aspek | Hasil |
|-------|-------|
| Tipe objek | `collections.OrderedDict` (bobot polos) |
| Jumlah tensor | 291 |
| Backbone | DINOv2 **ViT-S/14** — embed 384, 12 blok, 6 head, patch 14 |
| pos_embed | (1, 1370, 384) = 1369 patch + cls → grid 37×37 @ 518×518 |
| Head | decoder U-Net kustom: `adapters.0-3` (384→256), `bottleneck_fuse` (1024→512), `spatial_stem.stage_half/quarter/eighth`, `dec_8`(768→256), `dec_4`(384→128), `dec_2`(192→64), `dec_1`(64→32), `seg_head` 4 kelas |
| Metadata training | **tidak ada** — tanpa optimizer, epoch, args, metrics |
| Kelas | 0 Background, 1 Short_Mold, 2 Flash, 3 Minus_Collar |

Rekonstruksi arsitektur (`src/ml/dinov2_seg.py`) lolos `load_state_dict(strict=True)`
**0 missing / 0 unexpected** — jadi bentuk model 100% cocok dengan checkpoint.

## 2. Uji forward (test citra asli + sintetis)

Resolusi 518×518, normalisasi ImageNet, `model.eval()`.

| Input | Prediksi Background |
|-------|---------------------|
| zeros / gray / white / noise / blob / garis | **100.00%** (seg_head argmax → selalu BG) |
| 8 folder RAW (NG SHORT MOLD, NG MINUS COLLAR, NG FLASHES, OK, …) | **99.9–100.0%** |

Mean probabilitas per kelas nyaris konstan di semua input:
`[BG 0.835, 0.052, 0.058, 0.055]`. `maxprob` BG 0.91, tapi argmax **tidak pernah**
memilih kelas cacat.

Dicek di 5 resolusi (518², 896², 896×504, 504×896, 784²) → sama, ~83% BG.

## 3. Bukan soal wiring

Diuji 24 varian konfigurasi decoder (`probe_dino_wiring.py`): 3 set layer adapter
x 8 urutan concat skip-connect. Hasil: tak ada satu pun yang memisahkan NG dari OK.
Varian terbaik `rev(0,1,0)` memberi cacat **25.0% pada NG vs 26.6% pada OK** —
kedua gambar sama-sama "cacat" → tidak diskriminatif, hanya bising.

Fit urutan concat satu-satunya yang cocok tensor (0,0,0) = prediksi **0.00%**
cacat di kedua gambar.

## 4. Diagnosa fitur

| Titik | Spatial std |
|-------|-------------|
| backbone block3 tokens | 0.947 (berisi) |
| adapter maps | 0.51–0.84 |
| fused | 0.752 |
| dec_1 | 0.539 |
| **seg_head logit** | **0.043–0.077** (datar) |

Fitur decoder punya variansi spasial tinggi, tapi `seg_head` memetakannya ke
konstanta. Channel mean logit `[BG +1.67, -1.11, -0.99, -1.05]`; gap
`(defect_max - BG)` selalu negatif (max −0.38, 0% piksel >0).

**Kesimpulan:** backbone DINOv2 ter-inisialisasi (pretrained di-load), tapi
decoder/head yang seharusnya dilatih menghasilkan keputusan konstan → pseudo-label
semi-supervised kemungkinan membawa semua piksel ke BG, atau seg_head tidak
pernah menerima gradien yang berarti. Training gagal, bukan wiring.

## 5. Bukti bug sama seperti UNet

Pola identik dengan `unet_scratch_10shot_s42.pt` (lihat `audit_unet_scratch_10shot.md`):
model 10-shot dengan head kolaps ke kelas mayoritas. Dua arsitektur berbeda,
gejala sama → akar di pipeline training/label, bukan pilihan backbone.

## 6. Yang harus diminta ke Rifan

- Checkpoint dengan `model_state_dict` + `optimizer` + `epoch` + `args` + metrics,
  ATAU minimal checkpoint yang keluar piksel non-Background.
- File prediksi per citra: `{"filename","gt_class","pred_class","pred_conf","pred_area_pct"}`.
- Konfirmasi `dinov2_semi_10shot_s42.pt` final atau file gagal.
- Kalau pseudo-label jadi tersangka: kirim juga distribusi pseudo-label (berapa %
  piksel lolos threshold per kelas).

## 7. Integrasi yang sudah disiapkan (oleh Sukma)

Kode inference siap, tinggal model sehat masuk:

| File | Fungsi |
|------|--------|
| `src/ml/dinov2_seg.py` | Arsitektur; load `strict=True` 0/0; forward OK |
| `src/ml/infer.py` | Adapter: gambar → mask → `{class_name,confidence,area_pct,bbox}` |
| `src/backend/app/main.py` | `/api/detect` pakai `run_detect()` (bukan 501 lagi) |
| `tools/audit/probe_dino*.py` | Bukti audit, jalan CPU |

**Verifikasi e2e (`/api/detect` dengan `NG - MINUS COLLAR` asli):** HTTP 200,
`mock:false`, `model:dinov2_semi_10shot_s42`, `boxes:[]`, verdict `ACCEPT`.
Model ter-load sukses via `strict=True`; kosong karena checkpoint degenerate,
bukan karena bug adapter (adapter diuji dengan citra sintetis & assert bentuk
payload di `src/ml/infer.py` `__main__`).

Nol ubah UI: begitu checkpoint sehat, `/api/detect` langsung mengeluarkan kotak
nyata dan dashboard memakai `decide()` yang sudah ada.

**Catatan penting:** karena model sekarang degenerate, `/api/detect` selalu
mengembalikan `boxes=[]` → verdict **ACCEPT** untuk semua part. Jangan dipakai
demo ke dosen tanpa menyebut status checkpoint.

## 8. Reproduksi

```
python src/ml/dinov2_seg.py                      # load strict 0/0 + forward
python tools/audit/probe_dino.py                 # isi checkpoint (291 tensor)
python tools/audit/probe_dino_synth.py           # 6 input sintetis -> 100% BG
python tools/audit/probe_dino_real.py 3          # 8 folder RAW -> ~100% BG
python tools/audit/probe_dino_res.py             # 5 resolusi -> ~83% BG
python tools/audit/probe_dino_diag.py            # fitur berisi, head datar
python tools/audit/probe_dino_wiring.py          # 24 varian -> tak diskriminatif
```

Butuh: torch, opencv-python, numpy. CPU, tanpa GPU, tanpa dataset test.
