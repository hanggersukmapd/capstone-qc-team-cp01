# -*- coding: utf-8 -*-
"""Verifikasi rev4: cari sisa angka/kelas lama."""
import re

import docx

P = ("proposals/guide_captsone/"
     "PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261217_rev4.docx")
d = docx.Document(P)

BAD = r"2\.234|1\.787|\b224\b|\b223\b|\b989\b|1\.245|1\.314|\b880\b|\b174\b|\b266\b|\b260\b|silver|GRILLE|lima kelas|kelima kelas|lima kelas|dua part|D5"

hits = []
for i, p in enumerate(d.paragraphs):
    if re.search(BAD, p.text, re.I):
        hits.append(("P", i, p.text[:200]))

for ti, t in enumerate(d.tables):
    for ri, r in enumerate(t.rows):
        row = " | ".join(c.text.replace("\n", " ") for c in r.cells)
        if re.search(BAD, row, re.I):
            hits.append(("T", f"{ti}/{ri}", row[:250]))

print("=== SISA HIT (harus 0 atau dijelaskan) ===")
for h in hits:
    print(h[0], h[1], "|", h[2])
print("TOTAL:", len(hits))

print()
print("=== TABEL 3.1 ===")
for ri, r in enumerate(d.tables[4].rows):
    print(ri, "|", " || ".join(c.text.replace("\n", " ").strip() for c in r.cells))
print("=== TABEL 3.2 ===")
for ri, r in enumerate(d.tables[5].rows):
    print(ri, "|", " || ".join(c.text.replace("\n", " ").strip() for c in r.cells))
print("=== TABEL 6 baris 1 ===")
print(" || ".join(c.text.strip() for c in d.tables[6].rows[1].cells))
