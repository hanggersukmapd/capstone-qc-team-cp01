"""Perbaikan proposal 4 bab: pagination TOC + nomor halaman nyata (via Word COM).

Masalah yang diperbaiki:
  1. Setiap entri daftar isi/tabel/gambar punya <w:pageBreakBefore/> warisan prototipe
     -> satu entri = satu halaman (dokumen jadi 83 halaman).
  2. Semua nomor halaman entri daftar = "1" (teks statis).
  3. Entri "Lampiran 1 Komposisi Dataset" nyasar ke DAFTAR GAMBAR.
  4. DAFTAR LAMPIRAN cuma memuat 1 dari 2 lampiran.

Jalankan: .venv/Scripts/python.exe docs/laporan/fix_proposal_pagination.py
"""
import copy
import os
import re
import shutil

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.text.paragraph import Paragraph

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
BASE = "proposals/guide_captsone"
SRC = f"{BASE}/PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261215.docx"
OUT = f"{BASE}/PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261215_final.docx"


def norm(s):
    return re.sub(r"\s+", " ", s).strip().upper()


def is_list_style(par):
    n = par.style.name if par.style is not None else ""
    return n.startswith("toc") or n == "table of figures"


def set_pbb(par, on):
    pPr = par._p.get_or_add_pPr()
    el = pPr.find(W + "pageBreakBefore")
    if on and el is None:
        pPr.append(pPr.makeelement(W + "pageBreakBefore", {}))
    elif not on and el is not None:
        pPr.remove(el)


def entry_text(par):
    t = par.text
    return re.split(r"\t", t)[0].strip()


def make_entry(proto_p, style_par, text, page):
    el = copy.deepcopy(proto_p)
    q = Paragraph(el, style_par._parent)
    for r in list(q.runs)[1:]:
        r._r.getparent().remove(r._r)
    if q.runs:
        q.runs[0].text = text
    else:
        q.add_run(text)
    q.add_run("\t")
    q.add_run(str(page))
    set_pbb(q, False)
    return el


def main():
    shutil.copy(SRC, OUT)
    d = Document(OUT)
    ps = d.paragraphs

    # ---- 1. buang pageBreakBefore dari entri daftar ----
    n_pbb = 0
    for par in ps:
        if is_list_style(par):
            pPr = par._p.pPr
            if pPr is not None and pPr.find(W + "pageBreakBefore") is not None:
                set_pbb(par, False)
                n_pbb += 1

    # ---- 2. pastikan heading BAB/DAFTAR PUSTAKA/LAMPIRAN mulai halaman baru ----
    n_newpage = 0
    for par in ps:
        if par.style is not None and par.style.name == "Heading 1":
            t = norm(par.text)
            if t.startswith("BAB ") or t in ("DAFTAR PUSTAKA", "LAMPIRAN"):
                pPr = par._p.pPr
                if pPr is None or pPr.find(W + "pageBreakBefore") is None:
                    set_pbb(par, True)
                    n_newpage += 1

    # ---- 3. DAFTAR GAMBAR: buang entri Lampiran ----
    figs = [p for p in ps if p.style is not None and p.style.name == "table of figures"
            and norm(entry_text(p)).startswith("GAMBAR")]
    # tabel & gambar bercampur -> pisahkan berdasar posisi terhadap heading
    h_tab = next(p for p in ps if p.style and p.style.name == "Heading 1" and norm(p.text) == "DAFTAR TABEL")
    h_gam = next(p for p in ps if p.style and p.style.name == "Heading 1" and norm(p.text) == "DAFTAR GAMBAR")
    h_lam = next(p for p in ps if p.style and p.style.name == "Heading 1" and norm(p.text) == "DAFTAR LAMPIRAN")
    order = {id(p._p): i for i, p in enumerate(ps)}
    i_tab, i_gam, i_lam = order[id(h_tab._p)], order[id(h_gam._p)], order[id(h_lam._p)]

    stray = [p for p in ps if is_list_style(p) and order[id(p._p)] > i_gam
             and order[id(p._p)] < i_lam and norm(entry_text(p)).startswith("LAMPIRAN")]
    for p in stray:
        p._p.getparent().remove(p._p)

    # ---- 4. DAFTAR LAMPIRAN: bangun dari heading Lampiran x ----
    lamp_heads = [p for p in ps if p.style is not None and p.style.name == "Heading 2"
                  and norm(p.text).startswith("LAMPIRAN ")]
    proto = next(p for p in ps if p.style is not None and p.style.name == "table of figures")
    anchor = h_lam._p
    for p in [x for x in ps if is_list_style(x) and order[id(x._p)] > i_lam]:
        anchor = anchor.getnext()
        p._p.getparent().remove(p._p)
    for h in lamp_heads:
        anchor.addnext(make_entry(proto._p, h, h.text.strip(), 1))
        anchor = anchor.getnext()

    # ---- tulis dulu supaya pagination lanjut ----
    d.save(OUT)

    # ---- 5. ambil nomor halaman nyata dari Word ----
    import win32com.client
    tmp = os.path.abspath(OUT)
    app = win32com.client.Dispatch("Word.Application")
    app.Visible = False
    app.DisplayAlerts = 0
    doc = app.Documents.Open(tmp)
    # hanya heading & caption: teks body sering menyebut "Daftar Pustaka"/"Lampiran"
    # di subbab Sistematika Penulisan sehingga nomor halamannya salah kalau ikut diambil
    pages = {}
    for par in doc.Paragraphs:
        try:
            style = str(par.Style.NameLocal)
            txt = par.Range.Text
        except Exception:
            continue
        if not (style.startswith("Heading") or style == "Caption"):
            continue
        key = norm(txt.replace("\r", " ").replace("\x07", " ").replace("\x0b", " "))
        if not key:
            continue
        try:
            pages[key] = par.Range.Information(3)  # wdActiveEndPageNumber
        except Exception:
            continue
    total_pages = doc.ComputeStatistics(2)
    doc.Close(False)
    app.Quit()

    # ---- 6. tulis nomor halaman ke entri daftar ----
    d = Document(OUT)
    fixed, miss = 0, []
    for par in d.paragraphs:
        if not is_list_style(par):
            continue
        label = entry_text(par)
        key = norm(label)
        pg = pages.get(key)
        if pg is None:
            miss.append(label)
            continue
        runs = par.runs
        if not runs:
            continue
        runs[0].text = label
        for r in runs[1:]:
            r.text = ""
        par.add_run("\t")
        par.add_run(str(pg))
        fixed += 1
    d.save(OUT)

    print(f"pageBreakBefore dibuang : {n_pbb}")
    print(f"heading diberi pagebreak: {n_newpage}")
    print(f"entri lampiran nyasar dibuang: {len(stray)}")
    print(f"entri lampiran dibangun : {len(lamp_heads)}")
    print(f"nomor halaman terisi    : {fixed}")
    print(f"gagal cocok             : {miss}")
    print(f"total halaman           : {total_pages}")
    print(f"luaran                  : {OUT}")


if __name__ == "__main__":
    main()
