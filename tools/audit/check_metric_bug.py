#!/usr/bin/env python
"""Self-check audit UNet scratch — bukti bug metrik tanpa butuh checkpoint.

Jalan di CPU, ~5 detik, tanpa torch weights. Untuk demo ke dosen/Rifan:
tunjukkan bahwa model yang memprediksi KOSONG tetap dapat mIoU tinggi
kalau metriknya pakai `else 1.0`.

    python tools/audit/check_metric_bug.py
"""
import numpy as np


def compute_image_metrics_notebook(pred_mask, gt_mask, num_classes=4):
    """Persis logika notebook (bug: kelas absen -> IoU 1.0)."""
    ious = {}
    for c in range(num_classes):
        pc, gc = (pred_mask == c), (gt_mask == c)
        tp = np.logical_and(pc, gc).sum()
        fp = np.logical_and(pc, ~gc).sum()
        fn = np.logical_and(~pc, gc).sum()
        denom = tp + fp + fn
        ious[c] = (tp / denom) if denom > 0 else 1.0
    return float(np.mean(list(ious.values())))


def compute_image_metrics_corrected(pred_mask, gt_mask, num_classes=4):
    """Versi benar: kelas yang absen di GT DAN prediksi di-skip."""
    ious = {}
    for c in range(num_classes):
        pc, gc = (pred_mask == c), (gt_mask == c)
        denom = np.logical_and(pc, gc).sum() + np.logical_and(pc, ~gc).sum() \
            + np.logical_and(~pc, gc).sum()
        if denom == 0:
            continue  # absen di keduanya -> tidak dinilai
        ious[c] = np.logical_and(pc, gc).sum() / denom
    return float(np.mean(list(ious.values()))), len(ious)


if __name__ == "__main__":
    H, W = 504, 896
    gt = np.zeros((H, W), np.uint8)
    gt[100:200, 300:400] = 2  # GT berisi Flash
    empty = np.zeros((H, W), np.uint8)  # model memprediksi TIDAK ADA cacat

    buggy = compute_image_metrics_notebook(empty, gt)
    fixed, n = compute_image_metrics_corrected(empty, gt)

    print("Prediksi KOSONG (semua Background) vs GT berisi Flash:")
    print("  metrik notebook (else 1.0) : mIoU = %.4f" % buggy)
    print("  metrik benar (absen di-skip): mIoU = %.4f  (dari %d kelas dinilai)" % (fixed, n))
    print("  selisih                     : %.4f" % (buggy - fixed))
    print()
    print("Konstanta 0.75 di tabel rekap = (1+1+1+0)/4, bukan hasil belajar.")
    print()

    # kasus GT tanpa Flash sama sekali -> notebook beri Flash 1.0 gratis
    gt_ok = np.zeros((H, W), np.uint8)
    b2 = compute_image_metrics_notebook(empty, gt_ok)
    f2, n2 = compute_image_metrics_corrected(empty, gt_ok)
    print("Prediksi KOSONG vs GT TANPA cacat (citra OK):")
    print("  metrik notebook : mIoU = %.4f" % b2)
    print("  metrik benar    : mIoU = %.4f  (dari %d kelas)" % (f2, n2))

    assert buggy > 0.70, "bug metrik seharusnya menggelembungkan skor"
    assert fixed < buggy, "metrik benar harus lebih rendah dari versi bug"
    assert b2 == 1.0 and f2 == 1.0, "prediksi kosong vs GT OK memang sempurna"
    print("\nOK: semua assert lulus.")
