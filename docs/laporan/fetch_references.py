# -*- coding: utf-8 -*-
"""Unduh PDF referensi yang open access ke docs/referensi/ + tulis INDEX.md.

Sumber URL: Unpaywall (api.unpaywall.org), arXiv, halaman penerbit.
Tidak ada URL yang ditebak: kalau Unpaywall tidak punya lokasi OA, entri
ditandai GAGAL dan dibiarkan kosong.

Jalankan: .venv/Scripts/python.exe docs/laporan/fetch_references.py
"""
import json
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(r"C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team")
OUT = ROOT / "docs" / "referensi"
OUT.mkdir(parents=True, exist_ok=True)
UA = "ref-fetch/1.0 (mailto:hysp@student.ac.id)"
EMAIL = "hysp@student.ac.id"

# (nama file tanpa .pdf, DOI atau None, URL arXiv, label)
ITEMS = [
    ("2021_Bhatt_surface-defect-detection-review", "10.1115/1.4049535", None),
    ("2026_Bovo_defect-inspection-setups-injection-molding", "10.1038/s41598-026-52635-z", None),
    ("2016_Chen_XGBoost-scalable-tree-boosting", "10.1145/2939672.2939785", None),
    ("2009_Cormack_reciprocal-rank-fusion", "10.1145/1571941.1572114", None),
    ("2024_ElGhadoui_transfer-learning-injection-molding", "10.1007/s00170-024-13768-5", None),
    ("2021_Ha_CNN-defect-inspection-edge-computing-IIoT", "10.3390/app11146378", None),
    ("2022_Hu_fault-diagnosis-injection-molding-VGG16", "10.3390/su142114280", None),
    ("2021_Kim_multimodal-fault-detection-injection-molding", "10.1109/ACCESS.2021.3115665", None),
    ("2025_Liang_YOLOv8n-GSS-bearing-ring-defect", "10.3390/s25216504", None),
    ("2020_Lewis_retrieval-augmented-generation", "10.48550/arXiv.2005.11401", "2005.11401"),
    ("2024_Li_FSNB-YOLOv8-surface-defect", "10.3390/app14177913", None),
    ("2024_Oquab_DINOv2-robust-visual-features", "10.48550/arXiv.2304.07193", "2304.07193"),
    ("2016_Redmon_you-only-look-once", "10.1109/CVPR.2016.91", None),
    ("2024_Shi_plastic-gear-surface-defect-PGD-Net", "10.3390/s24144660", None),
    ("2022_Yuliyanto_inspeksi-permukaan-baja-anchor-free", "10.51903/juritek.v2i3.364", None),
    ("2024_Zhang_injection-molded-defect-multiplicative-fusion", "10.1038/s41598-024-81430-x", None),
    ("2023_Zhou_short-shot-prediction-transfer-learning", "10.3390/app132312868", None),
]


def fetch(url, timeout=90):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/pdf,*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), r.geturl()


def unpaywall(doi):
    url = f"https://api.unpaywall.org/v2/{doi}?email={EMAIL}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            return json.load(r)
    except Exception as e:
        return {"_error": str(e)}


rows = []
for name, doi, arxiv in ITEMS:
    path = OUT / f"{name}.pdf"
    cand = []
    note = ""
    if arxiv:
        cand.append(f"https://arxiv.org/pdf/{arxiv}")
    if doi:
        j = unpaywall(doi)
        if "_error" in j:
            note = f"unpaywall: {j['_error']}"
        else:
            locs = [j.get("best_oa_location") or {}] + (j.get("oa_locations") or [])
            for L in locs:
                u = (L or {}).get("url_for_pdf") or (L or {}).get("url")
                if u and u not in cand:
                    cand.append(u)
            note = f"is_oa={j.get('is_oa')}"

    ok = False
    err = ""
    for u in cand:
        try:
            blob, final = fetch(u)
            if blob[:5] == b"%PDF-" and len(blob) > 20000:
                path.write_bytes(blob)
                ok = True
                note = f"OK {len(blob)//1024} KB | {final[:90]}"
                break
            err = f"bukan PDF ({len(blob)} B)"
        except urllib.error.HTTPError as e:
            err = f"HTTP {e.code}"
        except Exception as e:
            err = type(e).__name__
        time.sleep(1)

    if not ok:
        note = (note + " | " + err).strip(" |")
    print(("OK   " if ok else "GAGAL") + f" {name}: {note}")
    rows.append((name, doi or (f"arXiv:{arxiv}" if arxiv else "-"), ok, note))
    time.sleep(1)

lines = ["# Indeks Referensi", "",
         "PDF hasil unduhan otomatis dari lokasi open access (Unpaywall/arXiv/penerbit).",
         "Entri berstatus GAGAL berarti tidak ada versi terbuka — perlu akses institusi.",
         "", "| Berkas | DOI / ID | Status | Catatan |", "|---|---|---|---|"]
for name, ident, ok, note in rows:
    lines.append(f"| `{name}.pdf` | {ident} | {'PDF' if ok else 'GAGAL'} | {note} |")
lines += ["", "## Tanpa PDF (buku / standar / perangkat lunak)", "",
          "| Entri | Alasan |", "|---|---|",
          "| Few (2012) | buku cetak, tidak OA |",
          "| Tufte (2001) | buku cetak, tidak OA |",
          "| ISO 9001:2026 | standar berbayar ISO, tidak OA |",
          "| ISO 20457:2026 | standar berbayar ISO, tidak OA |",
          "| Jocher dkk. (2023) | perangkat lunak, kode di GitHub |",
          "| Krevera Research (n.d.) | halaman web, bukan PDF |"]
(OUT / "INDEX.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\nINDEX:", OUT / "INDEX.md")
