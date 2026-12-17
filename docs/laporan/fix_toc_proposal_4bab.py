"""Rapikan daftar isi + daftar gambar PROPOSAL_PENELITIAN hasil rebuild_proposal_4bab_v2.py.

Daftar isi/daftar gambar/daftar tabel di dokumen ini teks statis (bukan field Word),
jadi harus ditulis ulang manual setelah struktur bab berubah.
"""
import copy
import re
from pathlib import Path

from docx import Document
from docx.text.paragraph import Paragraph

DOC = Path("proposals/guide_captsone/PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261215.docx")

TOC_LEVEL_STYLE = {1: "toc 1", 2: "toc 2", 3: "toc 3"}
FIG_STYLE = "table of figures"


def main():
    doc = Document(str(DOC))
    paras = doc.paragraphs

    # prototipe style
    proto_toc = {lv: None for lv in (1, 2, 3)}
    proto_fig = None
    for p in paras:
        if p.style is not None:
            nm = p.style.name
            if nm == "toc 1" and proto_toc[1] is None:
                proto_toc[1] = copy.deepcopy(p._p)
            elif nm == "toc 2" and proto_toc[2] is None:
                proto_toc[2] = copy.deepcopy(p._p)
            elif nm == "toc 3" and proto_toc[3] is None:
                proto_toc[3] = copy.deepcopy(p._p)
            elif nm == FIG_STYLE and proto_fig is None:
                proto_fig = copy.deepcopy(p._p)
    if any(v is None for v in proto_toc.values()) or proto_fig is None:
        raise SystemExit("prototipe style toc/table-of-figures tidak ketemu")

    def set_text(el, text):
        el = copy.deepcopy(el)
        par = Paragraph(el, doc._body)
        for r in list(par.runs)[1:]:
            r._r.getparent().remove(r._r)
        if par.runs:
            par.runs[0].text = text
        else:
            par.add_run(text)
        return el

    # --- kumpulkan heading nyata (setelah DAFTAR LAMPIRAN) ---
    entries = []
    grab = False
    for p in doc.paragraphs:
        t = p.text.strip()
        if not t or p.style is None:
            continue
        nm = p.style.name
        if nm == "Heading 1" and t.startswith("DAFTAR LAMPIRAN"):
            grab = True
            continue
        if not grab:
            continue
        if nm == "Heading 1":
            entries.append((1, t.replace("\n", " ").replace("  ", " ")))
        elif nm == "Heading 2":
            entries.append((2, t))
        elif nm == "Heading 3":
            entries.append((3, t))

    # --- tulis ulang daftar isi: setelah "DAFTAR LAMPIRAN" sampai sebelum "DAFTAR TABEL" ---
    body = doc.element.body
    start_el = end_el = None
    for p in doc.paragraphs:
        t = p.text.strip()
        if t.startswith("DAFTAR LAMPIRAN") and p.style.name == "Heading 1":
            start_el = p._p
        elif t.startswith("DAFTAR TABEL") and p.style.name == "Heading 1" and start_el is not None:
            end_el = p._p
            break
    if start_el is None or end_el is None:
        raise SystemExit("batas daftar isi tidak ketemu")

    old = []
    el = start_el.getnext()
    while el is not None and el is not end_el:
        nxt = el.getnext()
        old.append(el)
        el = nxt
    for e in old:
        body.remove(e)

    anchor = start_el
    for lv, txt in entries:
        new_el = set_text(proto_toc[lv], f"{txt}\t1")
        anchor.addnext(new_el)
        anchor = new_el

    # --- daftar gambar: urutkan ulang sesuai nomor ---
    fig_pars = [p for p in doc.paragraphs if p.style is not None and p.style.name == FIG_STYLE]
    figs = []
    for p in fig_pars:
        m = re.match(r"^Gambar (\d+)\.(\d+)\s+(.*?)(\t.*)?$", p.text.strip())
        if m:
            figs.append((int(m.group(1)), int(m.group(2)), m.group(3).strip()))
    if figs:
        figs.sort()
        for p, (ch, no, title) in zip(fig_pars, figs):
            new = f"Gambar {ch}.{no} {title}\t1"
            if p.runs:
                p.runs[0].text = new
                for r in list(p.runs)[1:]:
                    r.text = ""
            else:
                p.add_run(new)

    doc.save(str(DOC))
    print("daftar isi entri:", len(entries))
    print("daftar gambar entri:", len(figs))
    for e in entries:
        print("   ", e[0], e[1])


if __name__ == "__main__":
    main()
