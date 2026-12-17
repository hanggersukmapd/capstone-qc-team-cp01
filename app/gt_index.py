"""Index label ground-truth dari `RAW_IMAGE_PARTS/` (mode demo replay).

Tujuan: bisa demo sistem QUALITY CONTROL hari ini walau checkpoint model masih
degenerate, tanpa memalsukan angka. Label diambil dari anotasi QC asli yang
memang sudah tersimpan sebagai nama folder — bukan tebakan, bukan prediksi.

Aturan jujur:
- Payload hasil mode ini SELALU bertanda `source="ground_truth"` + `mock=false`.
- Tidak ada satu pun prediksi model yang diklaim. `boxes` sengaja kosong:
  dataset ini dilabeli per-gambar (image-level), bukan bounding box.
- Verdict tetap dihitung `shared.constants.decide()` — rule engine yang sama
  dengan jalur model, jadi skor/aturan yang tampil tetap bisa dipertanggungjawabkan.

Nama folder  -> kelas kontrak (shared.constants.CLASS_NAMES)
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "RAW_IMAGE_PARTS" / "PARTS"

# Scope penelitian (17 Des 2026): 1 part saja, 4 kelas, 920 citra.
# GRILLE ROOM VENT ASSY dikeluarkan dari dataset penelitian — foldernya tetap
# ada di disk sebagai arsip, tapi tidak diindeks di sini.
# Lihat docs/SESI_20261217_scope_1part.md.
PART_SCOPE = "PART UPPR-CVR LWR-CVR"

# Nama folder asli di dataset -> kelas kontrak. `OK` = negative class.
FOLDER_TO_CLASS = {
    "NG - SHORT MOLD": "short_shot",
    "NG - FLASHES": "flash",
    "NG - FILTER MEDIA OVER": "filter_media_over",
    "NG - MINUS COLLAR": "minus_collar",
    "OK": "OK",
}

IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def build_index() -> Dict[str, dict]:
    """nama file -> {label, part, folder, path}. Nama file di dataset unik
    karena mengandung nama part; duplikat dilewati sambil dilaporkan."""
    idx: Dict[str, dict] = {}
    dup = 0
    if not DATASET.exists():
        return idx
    for part_dir in sorted(DATASET.iterdir()):
        if not part_dir.is_dir():
            continue
        if part_dir.name != PART_SCOPE:
            continue
        for cls_dir in sorted(part_dir.iterdir()):
            if not cls_dir.is_dir():
                continue
            label = FOLDER_TO_CLASS.get(cls_dir.name)
            if label is None:
                continue
            for f in cls_dir.iterdir():
                if f.suffix.lower() not in IMG_EXT:
                    continue
                if f.name in idx:
                    dup += 1
                    continue
                idx[f.name] = {
                    "label": label,
                    "part": part_dir.name,
                    "folder": cls_dir.name,
                    "path": str(f),
                }
    if dup:
        print(f"[gt_index] {dup} nama file duplikat dilewati")
    return idx


def counts() -> Dict[str, int]:
    """Jumlah gambar per kelas — untuk ditampilkan di UI demo."""
    out: Dict[str, int] = {}
    for v in build_index().values():
        out[v["label"]] = out.get(v["label"], 0) + 1
    return out


if __name__ == "__main__":
    idx = build_index()
    print(f"total gambar berlabel: {len(idx)}")
    for k, n in sorted(counts().items(), key=lambda kv: -kv[1]):
        print(f"  {k:20s} {n}")
    # self-check: 4 kelas cacat + OK, total 920 (kontrak docs/defect_taxonomy.md)
    c = counts()
    assert set(c) == set(FOLDER_TO_CLASS.values()), c
    assert sum(c.values()) == 920, sum(c.values())
    assert c["OK"] == 365 and sum(v for k, v in c.items() if k != "OK") == 555, c
    print("gt_index self-check OK")
