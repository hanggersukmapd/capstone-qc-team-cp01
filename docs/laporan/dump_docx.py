# -*- coding: utf-8 -*-
"""Dump struktur docx: style, teks, [GAMBAR]/[TABEL], caption, versi docx.

Pakai: python docs/laporan/dump_docx.py <file.docx> [out.txt]
"""
import sys
from pathlib import Path

import docx
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

src = sys.argv[1] if len(sys.argv) > 1 else (
    r"proposals\guide_captsone\LAPORAN_CAPSTONE_TEMPLATE2026-FULL_Sukma_20261213.docx")
out = sys.argv[2] if len(sys.argv) > 2 else "_p.txt"
d = docx.Document(src)
lines = []
n_tbl = n_img = 0
for i, el in enumerate(d.element.body):
    if el.tag == qn("w:p"):
        p = Paragraph(el, d)
        img = " [GAMBAR]" if el.findall(".//" + qn("w:drawing")) else ""
        if img:
            n_img += 1
        lines.append("[%03d|%s]%s %s" % (i, p.style.name or "-", img,
                                          " ".join(p.text.split())[:150]))
    elif el.tag == qn("w:tbl"):
        t = Table(el, d)
        n_tbl += 1
        lines.append("[%03d|TABEL] %dx%d | %s" % (
            i, len(t.rows), len(t.columns),
            " ".join(t.rows[0].cells[0].text.split())[:40]))
Path(out).write_text("\n".join(lines), encoding="utf-8")
print("elemen", len(lines), "| gambar", n_img, "| tabel", n_tbl, "->", out)
