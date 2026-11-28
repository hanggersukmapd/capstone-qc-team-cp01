"""Parser knowledge base cacat injection molding.

Membaca file markdown di data/knowledge/*.md dan mengubahnya menjadi dokumen
yang siap diindeks untuk hybrid search (BM25 + dense embedding).

Struktur file yang diharapkan:

    # short_shot (D1)          <- H1 diabaikan
    - Kategori: Dimensional     <- front matter -> meta, BUKAN chunk
    - Severity: kritis

    ## Penyebab                 <- heading = nama seksi
    - bullet = satu unit knowledge
"""

from __future__ import annotations
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Dict

KB_DIR = Path(os.environ.get("KB_DIR") or
              Path(__file__).resolve().parents[2] / "data" / "knowledge")
TODO_MARK = "<!-- TODO -->"

# Mapping class_name -> metadata dari shared/constants (di-dup agar modul ini mandiri)
CLASS_META = {
    "short_shot":       {"kode": "D1", "kategori": "Dimensional", "severity": "kritis"},
    "flash":            {"kode": "D2", "kategori": "Dimensional", "severity": "mayor"},
    "warpage":          {"kode": "D3", "kategori": "Dimensional", "severity": "mayor"},
    "flow_mark":        {"kode": "S1", "kategori": "Surface",     "severity": "minor"},
    "silver_streak":    {"kode": "S2", "kategori": "Surface",     "severity": "minor"},
    "sink_mark":        {"kode": "S3", "kategori": "Surface",     "severity": "minor"},
    "weld_line":        {"kode": "S4", "kategori": "Surface",     "severity": "minor"},
    "scratch":          {"kode": "S5", "kategori": "Surface",     "severity": "minor"},
    "burn_mark":        {"kode": "M1", "kategori": "Material",    "severity": "kritis"},
    "color_deviation":  {"kode": "M2", "kategori": "Material",    "severity": "mayor"},
    "darkspot":         {"kode": "C1", "kategori": "Contamination","severity": "mayor"},
    "foreign_particle": {"kode": "C2", "kategori": "Contamination","severity": "kritis"},
}


@dataclass
class KBChunk:
    """Satu unit knowledge yang bisa di-retrieve dan di-sitasi."""
    class_name: str
    section: str          # nama heading, mis. "Penyebab"
    text: str             # isi bullet (bersih dari marker TODO)
    meta: Dict = field(default_factory=dict)


def _clean(text: str) -> str:
    return text.replace(TODO_MARK, "").strip()


def parse_knowledge_file(class_name: str) -> List[KBChunk]:
    """Parse satu file markdown → list KBChunk (judul + front matter tidak jadi chunk)."""
    path = KB_DIR / f"{class_name}.md"
    if not path.exists():
        return []

    base_meta = CLASS_META.get(class_name, {})
    content = path.read_text(encoding="utf-8")

    # Buang H1 + front matter: ambil hanya bagian mulai heading ## pertama
    parts = re.split(r"^##\s+", content, flags=re.M)
    sections = parts[1:]  # parts[0] = judul + front matter
    if not sections:      # file tanpa heading ## → seluruh isi satu seksi
        sections = [content]

    chunks: List[KBChunk] = []
    for sec in sections:
        lines = sec.splitlines()
        heading = lines[0].strip()
        body = lines[1:]

        bullets: List[str] = []
        buf: List[str] = []
        for line in body:
            if line.startswith("- "):
                if buf:
                    bullets.append(" ".join(buf))
                    buf = []
                bullets.append(line[2:])
            elif line.strip():
                buf.append(line.strip())
        if buf:
            bullets.append(" ".join(buf))

        for b in bullets:
            chunks.append(KBChunk(
                class_name=class_name,
                section=heading,
                text=_clean(b) or TODO_MARK,
                meta={**base_meta, "class_name": class_name, "section": heading,
                      "sumber_belum_lengkap": TODO_MARK in b},
            ))
    return chunks


def load_all_knowledge() -> List[KBChunk]:
    """Load semua 12 file knowledge → list KBChunk."""
    out: List[KBChunk] = []
    for class_name in CLASS_META:
        out.extend(parse_knowledge_file(class_name))
    return out


def class_has_content(class_name: str) -> bool:
    """True bila minimal satu seksi kelas ini sudah diisi (bukan placeholder)."""
    return any(not c.meta.get("sumber_belum_lengkap")
               for c in parse_knowledge_file(class_name))


def kb_coverage() -> Dict[str, Dict]:
    """Ringkasan per kelas: seksi terisi vs total."""
    out: Dict[str, Dict] = {}
    for class_name in CLASS_META:
        ch = parse_knowledge_file(class_name)
        terisi = sum(1 for c in ch if not c.meta.get("sumber_belum_lengkap"))
        out[class_name] = {"kode": CLASS_META[class_name]["kode"],
                           "severity": CLASS_META[class_name]["severity"],
                           "total": len(ch), "terisi": terisi,
                           "lengkap": terisi > 0 and terisi == len(ch)}
    return out


if __name__ == "__main__":
    chunks = load_all_knowledge()
    cov = kb_coverage()
    print(f"Total chunks: {len(chunks)}  | chunk terisi: "
          f"{sum(1 for c in chunks if not c.meta['sumber_belum_lengkap'])}")
    print(f"Kelas berisi: {sum(1 for v in cov.values() if v['terisi'])}/12")
    assert len(chunks) == 96, f"harus 12 kelas x 8 seksi, dapat {len(chunks)}"
    for c in chunks[:4]:
        print(f"  [{c.class_name}] {c.section}: {c.text[:60]!r}")
    print("parser OK")