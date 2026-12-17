# -*- coding: utf-8 -*-
"""Finalisasi pra-Turnitin (16 Des 2026).

Perbaikan:
  F1  hapus duplikasi kata "antarmuka web antarmuka web" (4.1)
  F2  gabung paragraf 3.2 yang mengulang siklus Prototype dua kali (175 & 176)
  F3  angka ABSTRACT disamakan ke gaya Indonesia (2,234 -> 2.234; 1,245 -> 1.245)
      supaya konsisten dengan ABSTRAK dan seluruh badan dokumen.
"""
import re
import shutil
from pathlib import Path

import docx

ROOT = Path(r"C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team")
SRC = (ROOT / "proposals" / "guide_captsone" /
       "PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261215_final.docx")

doc = docx.Document(str(SRC))
paras = doc.paragraphs
changed = []

# --- F1: duplikasi kata ---
for p in paras:
    if "antarmuka web antarmuka web" in p.text:
        for r in p.runs:
            if "antarmuka web antarmuka web" in r.text:
                r.text = r.text.replace("antarmuka web antarmuka web", "antarmuka web")
        if "antarmuka web antarmuka web" in p.text:
            # fallback: gabung runs
            txt = p.text.replace("antarmuka web antarmuka web", "antarmuka web")
            for i, r in enumerate(p.runs):
                r.text = txt if i == 0 else ""
        changed.append(("F1", "duplikasi kata 4.1"))

# --- F2: gabung 3.2 (paragraf 175 & 176 mengulang siklus Prototype) ---
i_desain = next(i for i, p in enumerate(paras)
                if p.text.strip().startswith("Desain penelitian mengikuti siklus"))
i_metode = next(i for i, p in enumerate(paras)
                if p.text.strip().startswith("Metode pengembangan yang dipakai"))
if i_metode == i_desain + 1:
    p_des, p_met = paras[i_desain], paras[i_metode]
    # ambil bagian yang tidak mengulang dari 176: mulai "Metode ini dipilih karena"
    t = p_met.text
    tail = t[t.find("Metode ini dipilih karena"):] if "Metode ini dipilih karena" in t else t
    # paragraf 175 dipertahankan, tambahkan sisa yang baru (usul iterasi + gambar)
    new = p_des.text.rstrip() + " " + tail
    # tulis ke p_des: satu run
    for run in p_des.runs[1:]:
        run.text = ""
    p_des.runs[0].text = new
    # kosongkan p_met lalu hapus elemennya
    p_met._element.getparent().remove(p_met._element)
    changed.append(("F2", "gabung 3.2 duplikat"))
else:
    changed.append(("F2", "SKIP: paragraf tidak berurutan"))

# --- F3: angka ABSTRACT ke gaya Indonesia ---
for p in paras:
    t = p.text
    if "2,234" in t or "1,245" in t:
        for r in p.runs:
            if "2,234" in r.text:
                r.text = r.text.replace("2,234", "2.234")
            if "1,245" in r.text:
                r.text = r.text.replace("1,245", "1.245")
        changed.append(("F3", "angka ABSTRACT -> gaya Indonesia"))
        break

OUT = (ROOT / "proposals" / "guide_captsone" /
       "PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261216.docx")
doc.save(str(OUT))
print("OUT:", OUT)
print("saved")
for c in changed:
    print(" ", c)
