# -*- coding: utf-8 -*-
"""Scan batch dataset -> database -> dashboard.

Satu perintah, dua mode, angka masuk ke SQLite yang sama dengan kiosk:

    # Mode MODEL: jalankan checkpoint sungguhan (DINOv2). Butuh torch.
    python tools/scan_batch.py --mode model --n 100

    # Mode LABEL ASLI: pakai label dari nama folder dataset (tanpa model).
    python tools/scan_batch.py --mode gt --n 200

Mode `model` mencatat `source="model"`, mode `gt` mencatat `source="gt_demo"`.
Jadi dashboard bisa memisahkan keduanya — itu inti kejujurannya.

Jalankan dari root project. Hasil ringkas dicetak + ditulis ke
`docs/scan_terakhir.md` supaya bisa dilampirkan di laporan.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from app.gt_index import build_index  # noqa: E402


def _pick_samples(index: dict, n: int) -> list[tuple[str, dict]]:
    """Ambil n sampel berimbang: separuh NG, separuh OK, semua kelas NG kebagian."""
    ng, ok = [], []
    for fn, meta in index.items():
        (ok if meta["label"] == "OK" else ng).append((fn, meta))

    # putar per kelas NG supaya 5 kelas kebagian, bukan cuma yang pertama
    by_class: dict[str, list] = {}
    for fn, meta in ng:
        by_class.setdefault(meta["label"], []).append((fn, meta))
    mixed_ng: list = []
    i = 0
    while len(mixed_ng) < len(ng):
        for cls in by_class.values():
            if i < len(cls):
                mixed_ng.append(cls[i])
        i += 1
        if i > 10000:
            break

    half = n // 2
    return mixed_ng[:half] + ok[: n - half]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["model", "gt"], required=True)
    ap.add_argument("--n", type=int, default=100, help="jumlah foto yang discan")
    ap.add_argument("--ckpt", default=None, help="path checkpoint (mode model)")
    args = ap.parse_args()

    index = build_index()
    samples = _pick_samples(index, args.n)
    if not samples:
        print("Tidak ada sampel.")
        return 1

    print(f"Mode      : {args.mode}")
    print(f"Sampel    : {len(samples)} foto "
          f"({sum(1 for _, m in samples if m['label'] != 'OK')} NG, "
          f"{sum(1 for _, m in samples if m['label'] == 'OK')} OK)")
    print("Memuat...\n")

    from app.model.predictor import Predictor
    from app import store

    p = Predictor(mock=False, gt=(args.mode == "gt"), ckpt=args.ckpt)
    if args.mode == "model":
        p.warmup()  # gagal keras kalau torch/checkpoint bermasalah

    t_start = time.perf_counter()
    conf = {"TP": 0, "TN": 0, "FP": 0, "FN": 0}  # terhadap label asli
    verdicts = {"ACCEPT": 0, "REVIEW": 0, "REJECT": 0}
    per_class: dict[str, dict[str, int]] = {}
    boxes_total = 0

    for k, (fn, meta) in enumerate(samples, 1):
        if args.mode == "gt":
            payload = p.predict_gt(fn)
        else:
            import cv2
            img = cv2.imread(str(meta["path"]))
            payload = p.predict_bgr(img)

        v = payload["verdict"]["verdict"]
        verdicts[v] = verdicts.get(v, 0) + 1
        boxes_total += len(payload.get("boxes", []))

        truth_ng = meta["label"] != "OK"
        pred_ng = v != "ACCEPT"
        key = ("TP" if pred_ng else "FN") if truth_ng else ("FP" if pred_ng else "TN")
        conf[key] += 1

        pc = per_class.setdefault(meta["label"], {"n": 0, "ng": 0})
        pc["n"] += 1
        pc["ng"] += int(pred_ng)

        store.record(payload, source="model" if args.mode == "model" else "gt_demo")

        if k % 25 == 0 or k == len(samples):
            print(f"  {k}/{len(samples)} ...")

    elapsed = time.perf_counter() - t_start
    tot = sum(conf.values())
    acc = 100.0 * (conf["TP"] + conf["TN"]) / tot if tot else 0.0
    recall = 100.0 * conf["TP"] / (conf["TP"] + conf["FN"]) if (conf["TP"] + conf["FN"]) else 0.0
    prec = 100.0 * conf["TP"] / (conf["TP"] + conf["FP"]) if (conf["TP"] + conf["FP"]) else 0.0

    lines = [
        "# Hasil scan terakhir",
        "",
        f"- Mode: **{args.mode}**",
        f"- Waktu: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- Jumlah foto: **{tot}**",
        f"- Durasi: {elapsed:.1f} detik ({elapsed / max(tot, 1) * 1000:.0f} ms/foto)",
        f"- Box cacat yang dihasilkan model: **{boxes_total}**",
        "",
        "## Verdict",
        "",
        "| Verdict | Jumlah |",
        "|---|---|",
    ]
    for v in ("ACCEPT", "REVIEW", "REJECT"):
        lines.append(f"| {v} | {verdicts.get(v, 0)} |")

    lines += [
        "",
        "## Dibandingkan label asli dataset",
        "",
        "| | Prediksi NG | Prediksi OK |",
        "|---|---|---|",
        f"| **Asli NG** | TP {conf['TP']} | FN {conf['FN']} |",
        f"| **Asli OK** | FP {conf['FP']} | TN {conf['TN']} |",
        "",
        f"- Akurasi: **{acc:.1f}%**",
        f"- Recall (NG tertangkap): **{recall:.1f}%**",
        f"- Precision: **{prec:.1f}%**",
        "",
        "## Per kelas",
        "",
        "| Label asli | n | Dinyatakan NG |",
        "|---|---|---|",
    ]
    for lab, c in sorted(per_class.items(), key=lambda x: -x[1]["n"]):
        lines.append(f"| {lab} | {c['n']} | {c['ng']} |")

    if args.mode == "model" and boxes_total == 0:
        lines += [
            "",
            "> **PERINGATAN:** model tidak menghasilkan satu pun box cacat. "
            "Semua verdict ACCEPT karena segmentasi kosong, bukan karena part "
            "benar-benar bagus. Lihat `docs/audit_dinov2_semi_10shot.md`.",
        ]

    text = "\n".join(lines) + "\n"
    out = ROOT / "docs" / "scan_terakhir.md"
    out.write_text(text, encoding="utf-8")

    print()
    print(text)
    print(f"Ringkasan ditulis ke: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
