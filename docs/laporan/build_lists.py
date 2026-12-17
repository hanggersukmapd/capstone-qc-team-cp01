# -*- coding: utf-8 -*-
"""Bangun ulang DAFTAR TABEL, DAFTAR GAMBAR, dan DAFTAR LAMPIRAN dari caption
yang benar-benar ada di dokumen.

Kenapa tidak pakai field TOC \\c milik template: field di template dipecah per
bab ("Tabel 4.", "Gambar 3.", "Gambar 4.", "Gambar 5."), sehingga caption pada
bab lain tidak pernah tertangkap, dan caption buatan generator tidak memakai
field SEQ sama sekali. Solusi di sini: setiap caption diberi bookmark, lalu tiap
entri daftar memakai PAGEREF ke bookmark tersebut. Nomor halaman diisi Word saat
field diperbarui (lihat update_fields.py).
"""
import re

from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm

CAP_RE = re.compile(r"^(Tabel|Gambar|Lampiran)\s+\d+(\.\s*\d+)?\s+\S")
# "Tabel 2. 1" -> "Tabel 2.1" (caption template menyisipkan spasi setelah titik)
NUM_GAP_RE = re.compile(r"^(\w+)((?:\s+\d+\.)*\s+\d+)\.\s+(\d+)")
LIST_STYLE = "table of figures"
# heading halaman depan yang tidak masuk DAFTAR ISI
TOC_SKIP = {"HALAMAN JUDUL", "HALAMAN PERNYATAAN KARYA SENDIRI", "HALAMAN PERSETUJUAN",
            "HALAMAN PERNYATAAN PERSETUJUAN PUBLIKASI", "ABSTRAK", "ABSTRACT"}
TOC_STYLE = {"Heading 1": "toc 1", "Heading 2": "toc 2", "Heading 3": "toc 3"}


def clean_label(label):
    m = NUM_GAP_RE.match(label)
    if not m:
        return label
    return f"{m.group(1)}{m.group(2)}.{m.group(3)}{label[m.end():]}"


def _add_bookmark(p, name, bid):
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(bid))
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(bid))
    pos = 1 if p._p.find(qn("w:pPr")) is not None else 0
    p._p.insert(pos, start)
    p._p.append(end)


def _add_pageref(p, name, size_pt=11):
    def run_with(child):
        r = OxmlElement("w:r")
        rPr = OxmlElement("w:rPr")
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(int(size_pt * 2)))
        rPr.append(sz)
        r.append(rPr)
        r.append(child)
        return r

    for kind in ("begin",):
        fc = OxmlElement("w:fldChar")
        fc.set(qn("w:fldCharType"), kind)
        p._p.append(run_with(fc))

    instr_run = OxmlElement("w:r")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" PAGEREF {name} \\h "
    instr_run.append(it)
    p._p.append(instr_run)

    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "separate")
    p._p.append(run_with(fc))

    t_run = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    t_run.append(t)
    p._p.append(t_run)

    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "end")
    p._p.append(run_with(fc))


def _remove_between(doc, start_heading, stop_headings):
    """Hapus semua paragraf setelah `start_heading` sampai heading penutup."""
    ps = doc.paragraphs
    i0 = next(i for i, p in enumerate(ps) if p.style.name.startswith("Heading")
              and p.text.strip().upper().startswith(start_heading))
    i1 = len(ps)
    for k in range(i0 + 1, len(ps)):
        if not ps[k].style.name.startswith("Heading"):
            continue
        t = ps[k].text.strip().upper()
        if any(t.startswith(s) for s in stop_headings):
            i1 = k
            break
    if i1 == len(ps):
        raise RuntimeError(f"heading penutup untuk {start_heading} tidak ketemu")
    for p in ps[i0 + 1:i1]:
        p._p.getparent().remove(p._p)
    return ps[i0]


def build(doc, paras, helpers):
    add_para_after = helpers["add_para_after"]

    # ---- 0. bangun DAFTAR ISI dari heading nyata ------------------------
    toc_items = []
    bid = 8000
    heading_blocks = ("DAFTAR ISI", "DAFTAR TABEL", "DAFTAR GAMBAR", "DAFTAR LAMPIRAN")
    for p in doc.paragraphs:
        if not p.style.name.startswith("Heading"):
            continue
        t = " ".join(p.text.split())  # rapikan newline judul bab
        up = t.upper()
        if up.startswith(heading_blocks):
            # DAFTAR ISI sendiri tidak didaftar ulang; daftar lain iya
            if not up.startswith("DAFTAR ISI") and p.style.name in TOC_STYLE:
                bid += 1
                bm = f"_Toc{bid}"
                _add_bookmark(p, bm, bid)
                toc_items.append((p.style.name, t, bm))
            continue
        if up in TOC_SKIP:
            continue
        if not t.strip():
            continue  # heading kosong warisan template
        if p.style.name in TOC_STYLE:
            bid += 1
            bm = f"_Toc{bid}"
            _add_bookmark(p, bm, bid)
            toc_items.append((p.style.name, t, bm))

    # ---- 1. kumpulkan caption + pasang bookmark -------------------------
    # Catatan: entri daftar lama memakai style "table of figures" dan tidak boleh
    # dianggap caption; caption asli selalu style Caption atau Normal di dalam bab.
    groups = {"Tabel": [], "Gambar": [], "Lampiran": []}
    bid = 9000
    in_list_block = False
    for p in doc.paragraphs:
        t = p.text.strip()
        if p.style.name.startswith("Heading"):
            in_list_block = t.upper().startswith(("DAFTAR ISI", "DAFTAR TABEL",
                                                  "DAFTAR GAMBAR", "DAFTAR LAMPIRAN"))
            continue
        if in_list_block or p.style.name == LIST_STYLE:
            continue
        if not t or len(t) > 160:
            continue
        m = CAP_RE.match(t)
        if not m:
            continue
        kind = m.group(1)
        label = " ".join(t.split("\t")[0].split())
        bid += 1
        bm = f"_Cap{kind}{bid}"
        _add_bookmark(p, bm, bid)
        if kind == "Tabel" and p.style.name != "Caption":
            p.style = doc.styles["Caption"]
        groups[kind].append((label, bm))

    # ---- 1b. rapikan spasi ganda caption template "Gambar 3. 1" -> "Gambar 3.1"
    # (caption template UMB menyusun teks statis "Gambar 3. " + field SEQ + "1";
    #  narasi & daftar memakai bentuk tanpa spasi, jadi caption diseragamkan)
    n_cap = 0
    for p in doc.paragraphs:
        if p.style.name != "Caption":
            continue
        for r in p.runs:
            if r.text.endswith(" ") and re.search(r"(Tabel|Gambar)\s+\d+\.\s*$", r.text):
                r.text = r.text.rstrip()
                n_cap += 1
    if n_cap:
        print(f"  caption: {n_cap} spasi sebelum nomor dirapikan")

    # ---- 2. bangun ulang tiga daftar ------------------------------------
    def rebuild(heading_text, stop, items, title_map):
        anchor = _remove_between(doc, heading_text, stop)
        anchor.style = doc.styles["Heading 1"]
        last = anchor
        for label, bm in items:
            label = clean_label(label)
            q = add_para_after(last, "", size=11, space_after=2, style=LIST_STYLE,
                               align=WD_ALIGN_PARAGRAPH.LEFT)
            pf = q.paragraph_format
            pf.tab_stops.add_tab_stop(Cm(15.4), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
            run = q.add_run(label + "\t")
            run.font.size = None
            _add_pageref(q, bm)
            last = q
        if not items:
            add_para_after(anchor, "(belum ada)", size=11, space_after=2)
        print(f"  {title_map}: {len(items)} entri")
        return len(items)

    # ---- 2b. bangun ulang DAFTAR ISI ------------------------------------
    anchor = _remove_between(doc, "DAFTAR ISI", {"DAFTAR TABEL", "BAB I"})
    anchor.style = doc.styles["Heading 1"]
    last = anchor
    for style_name, text, bm in toc_items:
        q = add_para_after(last, "", size=11, space_after=2,
                           style=TOC_STYLE[style_name], align=WD_ALIGN_PARAGRAPH.LEFT)
        pf = q.paragraph_format
        pf.tab_stops.add_tab_stop(Cm(15.4), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        q.add_run(text + "\t")
        _add_pageref(q, bm)
        last = q
    print(f"  DAFTAR ISI: {len(toc_items)} entri")
    n_isi = len(toc_items)

    n_tab = rebuild("DAFTAR TABEL", {"DAFTAR GAMBAR", "DAFTAR LAMPIRAN", "BAB I"}, groups["Tabel"], "DAFTAR TABEL")
    n_gam = rebuild("DAFTAR GAMBAR", {"DAFTAR LAMPIRAN", "BAB I"}, groups["Gambar"], "DAFTAR GAMBAR")
    n_lam = rebuild("DAFTAR LAMPIRAN", {"BAB I"}, groups["Lampiran"], "DAFTAR LAMPIRAN")

    print(f"daftar: isi {n_isi}, tabel {n_tab}, gambar {n_gam}, lampiran {n_lam}")
    return {"isi": n_isi, "tabel": n_tab, "gambar": n_gam, "lampiran": n_lam}
