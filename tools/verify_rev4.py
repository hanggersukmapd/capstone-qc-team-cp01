# -*- coding: utf-8 -*-
"""Verifikasi rev4: cari sisa angka/kelas lama.

Output dibagi dua:
  A. HIT YANG SENGAJA DIPERTAHANKAN  -> whitelist, penjelasannya dicetak
  B. SISA HIT TAK TERDUGA            -> harus 0 (kalau tidak nol, ada yang lupa disunting)

Whitelist di-index per nomor paragraf (urutan di d.paragraphs); kalau dokumen
bergeser, whitelist harus disesuaikan.
"""
import re
import sys

import docx

P = ("proposals/guide_captsone/"
     "PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261217_rev4.docx")
d = docx.Document(P)

BAD = r"2\.234|1\.787|\b224\b|\b223\b|\b989\b|1\.245|1\.314|\b880\b|\b174\b|\b266\b|\b260\b|silver|GRILLE|lima kelas|kelima kelas|lima kelas|dua part|D5"

hits_all = []
for i, p in enumerate(d.paragraphs):
    if re.search(BAD, p.text, re.I):
        hits_all.append(("P", i, p.text[:200]))

for ti, t in enumerate(d.tables):
    for ri, r in enumerate(t.rows):
        row = " | ".join(c.text.replace("\n", " ") for c in r.cells)
        if re.search(BAD, row, re.I):
            hits_all.append(("T", f"{ti}/{ri}", row[:250]))

# paragraf yang memang boleh menyebut hal lama, beserta alasannya
WHITELIST = {
    134: "Batasan no. 5 — alasan silver streak tidak dipakai (hanya ada di GRILLE)",
    214: "P214 — 'lima kelas (empat cacat dan OK)': 4+1=5, hitungan benar",
    229: "P229 — FR-1 'lima kelas (empat cacat dan OK)': 4+1=5, hitungan benar",
    295: "P295 — Tahap 3 — penjelasan silver/GRILLE di Bab III",
}
sengaja = [h for h in hits_all if h[0] == "P" and h[1] in WHITELIST]
tak_terduga = [h for h in hits_all if not (h[0] == "P" and h[1] in WHITELIST)]

print("=== A. HIT YANG SENGAJA DIPERTAHANKAN ===")
for h in sengaja:
    print(f"  {h[0]}[{h[1]}] {WHITELIST[h[1]]}")
if not sengaja:
    print("  (kosong)")

print()
print("=== B. SISA HIT TAK TERDUGA (harus 0) ===")
for h in tak_terduga:
    print(" ", h[0], h[1], "|", h[2])
print("TOTAL tak terduga:", len(tak_terduga))

print()
print("=== TABEL 3.1 ===")
for ri, r in enumerate(d.tables[4].rows):
    print(ri, "|", " || ".join(c.text.replace("\n", " ").strip() for c in r.cells))
print("=== TABEL 3.2 ===")
for ri, r in enumerate(d.tables[5].rows):
    print(ri, "|", " || ".join(c.text.replace("\n", " ").strip() for c in r.cells))
print("=== TABEL 6 baris 1 ===")
print(" || ".join(c.text.strip() for c in d.tables[6].rows[1].cells))

sys.exit(1 if tak_terduga else 0)
