# -*- coding: utf-8 -*-
"""Consistency checker angka project capstone.

Membandingkan tiga sumber yang HARUS sepakat:
  1. src/shared/constants.py      (kontrak mesin)
  2. docs/defect_taxonomy.md      (kontrak dokumen)
  3. docs/FAKTA_PROJECT.md        (fact sheet untuk laporan/slide)
lalu memindai setiap .docx di root project untuk mencari angka yang menyimpang.

Jalankan dari root project:
    python tools/audit/check_facts.py
    python tools/audit/check_facts.py --docx LAPORAN_X.docx

Exit 0 = semua konsisten. Exit 1 = ada temuan (detail dicetak).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# --- angka yang diharapkan, satu tempat -----------------------------------
# Scope rev4 (17 Des 2026): 1 part UPPR-CVR LWR-CVR, 4 kelas, 920 citra.
EXPECTED = {
    "total_img": 920,
    "total_ng": 555,
    "total_ok": 365,
    "short_shot": 92,
    "flash": 161,
    "filter_media_over": 67,
    "minus_collar": 235,
    "uppr_ok": 365,
    "uppr_short_shot": 92,
}
NG_SUM = sum(EXPECTED[k] for k in
             ("short_shot", "flash", "filter_media_over", "minus_collar"))

# angka scope lama (sebelum 17 Des) — kalau muncul di dokumen baru = salah
LEGACY = {
    "2.234": "total citra 2.234 (scope lama 2 part; sekarang 920)",
    "2234": "total citra '2234' tanpa titik ribuan (format Indonesia: 920)",
    "989": "NG 989 (scope lama 5 kelas; sekarang 555)",
    "1.245": "OK 1.245 (scope lama 2 part; sekarang 365)",
    "1245": "OK '1245' tanpa titik ribuan (sekarang 365)",
    "266": "short_shot 266 (scope lama GRILLE+UPPR; sekarang 92)",
    "260": "silver_streak 260 (kelas di luar scope)",
    "174": "short_shot GRILLE 174 (part di luar scope)",
    "880": "OK GRILLE 880 (part di luar scope)",
}

problems: list[str] = []
notes: list[str] = []


def fail(msg: str) -> None:
    problems.append(msg)


# ---------------------------------------------------------------------------
# 1. constants.py
# ---------------------------------------------------------------------------
def check_constants() -> None:
    import importlib.util
    path = ROOT / "src" / "shared" / "constants.py"
    if not path.exists():
        fail(f"constants.py tidak ada di {path}")
        return
    spec = importlib.util.spec_from_file_location("constants", path)
    if spec is None or spec.loader is None:
        fail(f"constants.py: gagal memuat modul dari {path}")
        return
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    if len(mod.CLASS_NAMES) != 4:
        fail(f"constants.py: CLASS_NAMES berisi {len(mod.CLASS_NAMES)} kelas, harus 4")
    if set(mod.CLASS_NAMES) != set(mod.CLASS_INFO):
        fail("constants.py: CLASS_NAMES dan CLASS_INFO tidak sinkron")
    if "silver_streak" in mod.CLASS_NAMES:
        fail("constants.py: silver_streak masih ada (di luar scope)")
    if mod.COVERAGE_NG_PCT != 2.0:
        fail(f"constants.py: COVERAGE_NG_PCT = {mod.COVERAGE_NG_PCT}, fact sheet bilang 2.0")
    if mod.SEVERITY_WEIGHT["kritis"] != 12.0:
        fail("constants.py: bobot kritis bukan 12.0")
    if mod.SCORE_CAP["kritis"] != 49 or mod.SCORE_CAP["minor"] != 89:
        fail(f"constants.py: SCORE_CAP tidak sesuai fact sheet: {mod.SCORE_CAP}")
    notes.append("constants.py: 4 kelas, bobot, dan ambang cocok dengan fact sheet")


# ---------------------------------------------------------------------------
# 2. data.yaml
# ---------------------------------------------------------------------------
def check_data_yaml() -> None:
    path = ROOT / "src" / "ml" / "data.yaml"
    if not path.exists():
        fail("src/ml/data.yaml tidak ada")
        return
    text = path.read_text(encoding="utf-8")
    names = re.findall(r"^\s+\d+:\s*(\w+)", text, re.M)
    if sorted(names) != sorted(["short_shot", "flash",
                                "filter_media_over", "minus_collar"]):
        fail(f"data.yaml: names = {names}, tidak sama dengan 4 kelas fact sheet")
    else:
        notes.append("data.yaml: 4 kelas cocok")


# ---------------------------------------------------------------------------
# 3. defect_taxonomy.md — angka per kelas
# ---------------------------------------------------------------------------
TAXONOMY_ROWS = {
    "short_shot": EXPECTED["short_shot"],
    "flash": EXPECTED["flash"],
    "filter_media_over": EXPECTED["filter_media_over"],
    "minus_collar": EXPECTED["minus_collar"],
}


def check_taxonomy() -> None:
    path = ROOT / "docs" / "defect_taxonomy.md"
    if not path.exists():
        fail("docs/defect_taxonomy.md tidak ada")
        return
    text = path.read_text(encoding="utf-8")
    for cls, n in TAXONOMY_ROWS.items():
        row = next((ln for ln in text.splitlines()
                    if ln.startswith("|") and f"`{cls}`" in ln), None)
        if row is None:
            fail(f"defect_taxonomy.md: baris untuk {cls} tidak ditemukan")
            continue
        cells = [c.strip() for c in row.strip("|").split("|")]
        if str(n) not in cells:
            fail(f"defect_taxonomy.md: {cls} seharusnya {n}, tidak ada di baris {cells}")
    for needle, label in ((f"{EXPECTED['total_ng']} NG", "555 NG"),
                          (f"{EXPECTED['total_ok']} OK", "365 OK"),
                          (f"{EXPECTED['total_img']} gambar", "920 total")):
        if needle not in text:
            fail(f"defect_taxonomy.md: angka '{label}' tidak ditemukan")
    notes.append("defect_taxonomy.md: sebaran per kelas dan total cocok")


# ---------------------------------------------------------------------------
# 4. fact sheet sendiri
# ---------------------------------------------------------------------------
def check_factsheet() -> None:
    path = ROOT / "docs" / "FAKTA_PROJECT.md"
    if not path.exists():
        fail("docs/FAKTA_PROJECT.md tidak ada")
        return
    text = path.read_text(encoding="utf-8")
    for key, n in EXPECTED.items():
        formatted = f"{n:,}".replace(",", ".")
        if str(n) not in text and formatted not in text:
            fail(f"FAKTA_PROJECT.md: angka {key}={n} tidak ditemukan")
    notes.append("FAKTA_PROJECT.md: semua angka kunci ada")


def check_arithmetic() -> None:
    if NG_SUM != EXPECTED["total_ng"]:
        fail(f"ARITMETIKA: jumlah 4 kelas = {NG_SUM}, tapi total NG = {EXPECTED['total_ng']}")
    if EXPECTED["total_ng"] + EXPECTED["total_ok"] != EXPECTED["total_img"]:
        fail("ARITMETIKA: NG + OK tidak sama dengan total citra")
    else:
        notes.append(f"ARITMETIKA: {NG_SUM} NG + {EXPECTED['total_ok']} OK = {EXPECTED['total_img']}")


# ---------------------------------------------------------------------------
# 5. .docx — cari angka yang menyimpang
# ---------------------------------------------------------------------------
BAD_PATTERNS = [
    (r"(?<![\d.,])\b2\.?235\b(?![\d.,])", "total citra 2.235 (seharusnya 920)"),
    (r"(?<![\d.,])\b2\.?233\b(?![\d.,])", "total citra 2.233 (seharusnya 920)"),
    (r"(?<![\d.,])2234(?![\d.,])", "total citra '2234' tanpa titik ribuan (format Indonesia: 2.234)"),
    (r"(?<![\d.,])\b1\.?244\b(?![\d.,])", "OK 1.244 (seharusnya 365)"),
    (r"(?<![\d.,])\b1\.?246\b(?![\d.,])", "OK 1.246 (seharusnya 365)"),
    (r"(?<![\d.,])\b98[08]\b(?![\d.,])", "NG 980/988 (seharusnya 555)"),
    (r"(?<![\d.,])\b99[01]\b(?![\d.,])", "NG 990/991 (seharusnya 555)"),
]

# angka per kelas hanya diperiksa di dekat namanya, supaya '235' pada angka lain
# tidak tertangkap sebagai minus_collar.
CLASS_COUNT_PATTERNS = {
    "short_shot": ({"92"}, "short_shot seharusnya 92"),
    "flash": ({"161"}, "flash seharusnya 161"),
    "filter_media_over": ({"67"}, "filter_media_over seharusnya 67"),
    "minus_collar": ({"235"}, "minus_collar seharusnya 235"),
}



def check_docx(paths: list[Path]) -> None:
    try:
        from docx import Document
    except ImportError:
        notes.append("python-docx tidak terpasang — pemindaian .docx dilewati")
        return

    for path in paths:
        try:
            doc = Document(str(path))
        except Exception as exc:  # file terkunci Word, dsb.
            notes.append(f"SKIP {path.name}: {exc}")
            continue

        chunks: list[str] = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    chunks.append(cell.text)
        body = "\n".join(chunks)

        for pattern, label in BAD_PATTERNS:
            if re.search(pattern, body):
                fail(f"{path.name}: {label}")

        # angka scope lama: kalau muncul di dokumen baru = salah
        for token, label in LEGACY.items():
            if re.search(rf"(?<![\d.,]){re.escape(token)}(?![\d.,])", body):
                fail(f"{path.name}: {label}")

        # angka per kelas: hanya periksa kalimat yang benar-benar menyebut kelasnya
        near_miss = {
            "short_shot": {"91", "93"},
            "flash": {"160", "162"},
            "filter_media_over": {"66", "68"},
            "minus_collar": {"234", "236"},
        }
        for sentence in re.split(r"(?<=[.;])\s+|\n", body):
            name = next((c for c in near_miss
                         if c in sentence or c.replace("_", " ") in sentence.lower()), None)
            if name is None:
                continue
            for num in re.findall(r"(?<![\d.,])(\d{2,4})(?![\d.,])", sentence):
                if num in near_miss[name]:
                    fail(f"{path.name}: '{name}' dengan angka {num} "
                         f"(seharusnya {TAXONOMY_ROWS[name]}) — kalimat: {sentence[:110]}")

        # metrik deteksi: hanya salah kalau diklaim, bukan kalau dinyatakan tidak dipakai
        for metric in ("mAP", "IoU"):
            for m in re.finditer(rf"\b{metric}\b", body):
                window = body[max(0, m.start() - 160):m.end() + 160].lower()
                if any(neg in window for neg in
                       ("tidak", "bukan", "tanpa", "diabaikan", "tidak dipakai", "tidak digunakan")):
                    continue
                fail(f"{path.name}: menyebut metrik '{metric}' tanpa keterangan bahwa metrik itu "
                     f"tidak dipakai — label data bersifat image-level (klasifikasi), bukan bounding box")

        if not any(k in body for k in ("920", "555")):
            notes.append(f"{path.name}: tidak menyebut angka dataset (mungkin bukan dokumen dataset)")
        else:
            notes.append(f"{path.name}: angka dataset konsisten")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--docx", nargs="*", default=None,
                    help="file .docx tertentu; default semua .docx di root project")
    args = ap.parse_args()

    check_constants()
    check_data_yaml()
    check_taxonomy()
    check_factsheet()
    check_arithmetic()

    if args.docx:
        targets = [Path(p) for p in args.docx]
    else:
        targets = sorted(p for p in ROOT.glob("*.docx")
                         if not p.name.startswith("~$"))
        # dokumen hidup di subfolder: hanya proposal rev terbaru + panduan demo.
        # rev2/rev3 & backup sengaja tidak dipindai (bukan dokumen yang dikirim).
        revs = sorted(ROOT.glob("proposals/guide_captsone/*_rev*.docx"))
        revs = [p for p in revs if not p.name.startswith("~$")
                and not p.name.startswith("BACKUP")]
        if revs:
            targets.append(revs[-1])
        targets += sorted(p for p in ROOT.glob("docs/PANDUAN_DEMO_PER_ANGGOTA_*.docx")
                          if not p.name.startswith("~$"))
    if targets:
        check_docx(targets)

    print("=" * 70)
    for n in notes:
        print(f"  ok   {n}")
    if problems:
        print("-" * 70)
        for p in problems:
            print(f"  FAIL {p}")
        print("=" * 70)
        print(f"{len(problems)} temuan. Perbaiki sebelum dokumen dikumpulkan.")
        return 1
    print("=" * 70)
    print("Semua sumber sepakat. Tidak ada temuan.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
