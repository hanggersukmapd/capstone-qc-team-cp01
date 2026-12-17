"""Perbaikan final proposal 4 bab (Hangger Sukma Prima Darsono).

Masukan : PROPOSAL_PENELITIAN_..._20261215.docx
Luaran  : PROPOSAL_PENELITIAN_..._20261215_final.docx

Yang diperbaiki
  1. <w:pageBreakBefore/> warisan prototipe pada tiap entri daftar dibuang
     (dulu 1 entri = 1 halaman, dokumen jadi 83 halaman).
  2. DAFTAR ISI / DAFTAR TABEL / DAFTAR GAMBAR / DAFTAR LAMPIRAN dibangun ulang
     dari heading & caption nyata, lengkap (ABSTRAK, ABSTRACT, 2 lampiran).
  3. Lampiran 1 tidak lagi punya caption ganda tanpa isi.
  4. Tiga section seperti template: halaman judul (tanpa nomor), front matter
     angka romawi kecil, batang tubuh angka arab mulai 1.
  5. Nomor halaman tiap entri daftar diisi nomor sebenarnya lewat Word COM.

Jalankan: .venv/Scripts/python.exe docs/laporan/fix_proposal_final.py
"""
import copy
import os
import re
import shutil

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
BASE = "proposals/guide_captsone"
SRC = f"{BASE}/PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261215.docx"
OUT = f"{BASE}/PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261215_final.docx"

SKIP_H1 = {"HALAMAN JUDUL", "HALAMAN PERNYATAAN KARYA SENDIRI", "HALAMAN PERSETUJUAN",
           "HALAMAN PERNYATAAN PERSETUJUAN PUBLIKASI", "DAFTAR ISI"}


def norm(s):
    return re.sub(r"\s+", " ", s.replace("\x0b", " ")).strip().upper()


def is_list(par):
    n = par.style.name if par.style is not None else ""
    return n.startswith("toc") or n == "table of figures"


def set_pbb(par, on):
    pPr = par._p.get_or_add_pPr()
    el = pPr.find(W + "pageBreakBefore")
    if on and el is None:
        pPr.append(pPr.makeelement(W + "pageBreakBefore", {}))
    elif not on and el is not None:
        pPr.remove(el)


def roman(n):
    vals = [(1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"),
            (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
    out = ""
    for v, s in vals:
        while n >= v:
            out += s
            n -= v
    return out


def clone_entry(proto, parent, text):
    el = copy.deepcopy(proto._p if isinstance(proto, Paragraph) else proto)
    q = Paragraph(el, parent)
    for r in list(q.runs)[1:]:
        r._r.getparent().remove(r._r)
    if q.runs:
        q.runs[0].text = text
    else:
        q.add_run(text)
    set_pbb(q, False)
    return el


def heading_par(paras, text):
    for p in paras:
        if p.style is not None and p.style.name in ("Heading 1", "Heading 2") and norm(p.text) == text:
            return p
    raise KeyError(text)


def clear_between(head_par, stop_par):
    """Hapus paragraf daftar antara dua heading."""
    el, kill = head_par._p.getnext(), []
    while el is not None and el is not stop_par._p:
        nxt = el.getnext()
        if el.tag == W + "p":
            q = Paragraph(el, head_par._parent)
            if is_list(q):
                kill.append(el)
        el = nxt
    for e in kill:
        e.getparent().remove(e)


def build_list(head_par, stop_par, items, proto1, proto2):
    anchor = head_par._p
    for text, lvl in items:
        proto = proto1 if lvl == 1 else proto2
        anchor.addnext(clone_entry(proto, head_par, text))
        anchor = anchor.getnext()
    return anchor


def main():
    shutil.copy(SRC, OUT)
    d = Document(OUT)
    ps = d.paragraphs

    # ---------- 1. buang page break per entri ----------
    for par in ps:
        if is_list(par):
            set_pbb(par, False)

    # ---------- 2. heading bab selalu mulai halaman baru ----------
    for par in ps:
        if par.style is not None and par.style.name == "Heading 1":
            t = norm(par.text)
            if t.startswith("BAB ") or t in ("DAFTAR PUSTAKA", "LAMPIRAN"):
                set_pbb(par, True)

    # ---------- 3. prototipe entri ----------
    proto1 = next(p for p in ps if p.style is not None and p.style.name == "toc 1")
    proto2 = next(p for p in ps if p.style is not None and p.style.name == "toc 2")
    protof = next(p for p in ps if p.style is not None and p.style.name == "table of figures")

    # ---------- 4. DAFTAR ISI ----------
    h_isi = heading_par(ps, "DAFTAR ISI")
    h_tab = heading_par(ps, "DAFTAR TABEL")
    clear_between(h_isi, h_tab)
    items = []
    # front matter sebelum DAFTAR ISI (ABSTRAK, ABSTRACT, KATA PENGANTAR) ikut didaftar
    for p in d.paragraphs:
        if p._p is h_isi._p:
            break
        if p.style is not None and p.style.name == "Heading 1":
            t = norm(p.text)
            if t in ("ABSTRAK", "ABSTRACT"):
                items.append((p.text.strip(), 1))
    started = False
    for p in d.paragraphs:
        if p._p is h_isi._p:
            started = True
            continue
        if not started:
            continue
        st = p.style.name if p.style is not None else ""
        if st == "Heading 1":
            t = norm(p.text)
            if t in SKIP_H1:
                continue
            if t == "LAMPIRAN":
                items.append(("LAMPIRAN", 1))
                continue
            items.append((re.sub(r"\s+", " ", p.text.replace("\x0b", " ")).strip(), 1))
        elif st == "Heading 2":
            items.append((p.text.strip(), 2))
    build_list(h_isi, h_tab, items, proto1, proto2)

    # ---------- 5. DAFTAR TABEL ----------
    h_gam = heading_par(d.paragraphs, "DAFTAR GAMBAR")
    h_lam = heading_par(d.paragraphs, "DAFTAR LAMPIRAN")
    clear_between(h_tab, h_gam)
    tabs = [p.text.strip() for p in d.paragraphs
            if p.style is not None and p.style.name == "Caption"
            and re.match(r"^Tabel \d+\.\d+", p.text.strip())]
    build_list(h_tab, h_gam, [(t, 1) for t in tabs], protof, protof)

    # ---------- 6. DAFTAR GAMBAR ----------
    clear_between(h_gam, h_lam)
    figs = [p.text.strip() for p in d.paragraphs
            if p.style is not None and p.style.name == "Caption"
            and re.match(r"^Gambar \d+\.\d+", p.text.strip())]
    build_list(h_gam, h_lam, [(t, 1) for t in figs], protof, protof)

    # ---------- 7. DAFTAR LAMPIRAN ----------
    h_bab1 = next(p for p in d.paragraphs
                  if p.style is not None and p.style.name == "Heading 1" and norm(p.text).startswith("BAB I"))
    clear_between(h_lam, h_bab1)
    lamps = [p.text.strip() for p in d.paragraphs
             if p.style is not None and p.style.name == "Heading 2"
             and norm(p.text).startswith("LAMPIRAN ")]
    last = build_list(h_lam, h_bab1, [(t, 2) for t in lamps], proto2, proto2)

    # ---------- 8. Lampiran 1: buang caption ganda, isi dengan rujukan ----------
    ps = d.paragraphs
    h_l1 = next(p for p in ps if p.style is not None and p.style.name == "Heading 2"
                and norm(p.text).startswith("LAMPIRAN 1"))
    kill = []
    el = h_l1._p.getnext()
    while el is not None:
        q = Paragraph(el, h_l1._parent)
        if q.style is not None and q.style.name == "Heading 2":
            break
        if q.style is not None and q.style.name == "Caption":
            kill.append(el)
        el = el.getnext()
    for e in kill:
        e.getparent().remove(e)
    body = ("Komposisi dataset penelitian disajikan pada Tabel 3.1. Data berasal dari arsip "
            "produksi dua part: GRILLE ROOM VENT ASSY sebanyak 1.314 citra dan UPPR-CVR LWR-CVR "
            "sebanyak 920 citra, dengan total 2.234 citra. Komposisi per kelas cacat: short shot "
            "266, flash 161, silver streak 260, filter media over 67, dan minus collar 235 citra, "
            "ditambah 1.245 citra OK. Berkas kontrak data memuat kode kelas, tingkat keparahan, "
            "dan pemetaan nama folder lapangan ke kode kelas.")
    new_p = d.add_paragraph(body)
    for r in new_p.runs:
        r.font.name = "Times New Roman"
        r.font.size = None
    h_l1._p.addnext(new_p._p)

    # ---------- 9. tiga section: judul / front matter romawi / tubuh arab ----------
    body_sect = d.element.body.find(W + "sectPr")
    h_per = next(p for p in d.paragraphs if p.style is not None and p.style.name == "Heading 1"
                 and norm(p.text) == "HALAMAN PERNYATAAN KARYA SENDIRI")
    prev = h_per._p.getprevious()
    prev.get_or_add_pPr().append(copy.deepcopy(body_sect))
    last.get_or_add_pPr().append(copy.deepcopy(body_sect))

    d.save(OUT)
    d = Document(OUT)
    secs = d.sections
    assert len(secs) == 3, f"section jadi {len(secs)}"

    def set_pgnum(sect, fmt=None, start=None):
        pPr = sect._sectPr
        el = pPr.find(W + "pgNumType")
        if el is None:
            el = pPr.makeelement(W + "pgNumType", {})
            pPr.append(el)
        if fmt:
            el.set(W + "fmt", fmt)
        elif W + "fmt" in el.attrib:
            del el.attrib[W + "fmt"]
        if start is not None:
            el.set(W + "start", str(start))

    def footer_page(sect, with_number=True):
        # semua section hasil deepcopy sectPr menunjuk part footer yang SAMA,
        # jadi footer diisi sekali lalu section tanpa nomor cukup melepas rujukannya
        f = sect.footer
        p = f.paragraphs[0]
        for child in list(p._p):
            if child.tag != W + "pPr":
                p._p.remove(child)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if with_number:
            fld = p._p.makeelement(W + "fldSimple", {W + "instr": " PAGE "})
            r = p._p.makeelement(W + "r", {})
            t = p._p.makeelement(W + "t", {})
            t.text = "1"
            r.append(t)
            fld.append(r)
            p._p.append(fld)

    def drop_footer(sect):
        for tag in ("footerReference", "firstFooterReference", "evenFooterReference",
                    "headerReference", "firstHeaderReference", "evenHeaderReference"):
            for el in sect._sectPr.findall(qn("w:" + tag)):
                sect._sectPr.remove(el)

    set_pgnum(secs[0], None, 0)
    set_pgnum(secs[1], "lowerRoman", 1)
    set_pgnum(secs[2], "decimal", 1)
    drop_footer(secs[0])          # halaman judul tanpa nomor
    footer_page(secs[1], True)    # front matter romawi
    d.save(OUT)

    # ---------- 10. nomor halaman nyata dari Word ----------
    import win32com.client
    path = os.path.abspath(OUT)
    app = win32com.client.Dispatch("Word.Application")
    app.Visible = False
    app.DisplayAlerts = 0
    doc = app.Documents.Open(path)
    doc.Repaginate()
    body_start = None
    labels = {}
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
        phys = par.Range.Information(3)
        if key.startswith("BAB I PENDAHULUAN"):
            body_start = phys
        labels[key] = phys
    total = doc.ComputeStatistics(2)
    doc.Close(False)
    app.Quit()
    assert body_start, "batas BAB I tidak terdeteksi"

    def label(phys):
        return str(phys - body_start + 1) if phys >= body_start else roman(phys - 1)

    # ---------- 11. tulis nomor ke entri daftar ----------
    d = Document(OUT)
    fixed, miss = 0, []
    for par in d.paragraphs:
        if not is_list(par):
            continue
        name = re.split(r"\t", par.text)[0].strip()
        phys = labels.get(norm(name))
        if phys is None:
            miss.append(name)
            continue
        if not par.runs:
            continue
        par.runs[0].text = name
        for r in par.runs[1:]:
            r.text = ""
        par.add_run("\t")
        par.add_run(label(phys))
        fixed += 1
    d.save(OUT)

    print(f"entri daftar diisi : {fixed}")
    print(f"tidak cocok        : {miss}")
    print(f"total halaman      : {total}")
    print(f"BAB I di halaman   : {body_start} (fisik)")
    print(f"luaran             : {OUT}")


if __name__ == "__main__":
    main()
