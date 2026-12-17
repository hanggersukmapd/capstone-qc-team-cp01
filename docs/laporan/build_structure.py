# -*- coding: utf-8 -*-
"""Rapikan struktur akhir laporan TANPA mengubah susunan isi proposal.

Tiga pekerjaan:
1. Buang content control TOC asli Word (w:sdt) yang dirender template. Template
   UMB memuat field ``TOC \\o "1-3"`` dan DAFTAR ISI manual sekaligus, sehingga
   setelah build_lists.py membangun ulang daftar, daftar isi tampil dua kali.
   Yang dipertahankan: DAFTAR ISI manual (susunannya sudah disepakati).
2. Buang heading kosong warisan template dan paragraf kosong beruntun
   (spacer manual) supaya jarak antarblok konsisten.
3. Pasang pageBreakBefore pada setiap Heading 1 -> satu tema satu lembar,
   setiap pindah bab lembar baru.
4. Ganti Lampiran 1 "Hasil Wawancara" -> komposisi dataset (metode
   pengumpulan data = analisis dokumen, tanpa wawancara).
"""
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

FONT = "Times New Roman"

# heading yang tidak perlu dipaksa halaman baru: halaman pertama dokumen
NO_BREAK_FIRST = {"HALAMAN JUDUL"}


def _drop_sdt(doc):
    """Buang seluruh content control (TOC asli Word bila ada)."""
    n = 0
    for sdt in doc.element.body.findall(qn("w:sdt")):
        sdt.getparent().remove(sdt)
        n += 1
    if n:
        print(f"  struktur: {n} content control TOC asli dibuang")
    return n


def _drop_empty(doc):
    """Buang heading kosong + paragraf kosong beruntun (spacer template)."""
    n_head = n_blank = 0
    prev_blank = False
    for p in list(doc.paragraphs):
        txt = p.text.strip()
        has_drawing = bool(p._p.findall(".//" + qn("w:drawing")))
        is_heading = p.style.name.startswith("Heading")
        if is_heading and not txt:
            p._p.getparent().remove(p._p)
            n_head += 1
            prev_blank = True
            continue
        blank = not txt and not has_drawing
        if blank:
            if prev_blank:
                p._p.getparent().remove(p._p)
                n_blank += 1
            prev_blank = True
        else:
            prev_blank = False
    print(f"  struktur: {n_head} heading kosong, {n_blank} paragraf kosong berlebih dibuang")


def _page_break_headings(doc):
    """pageBreakBefore untuk setiap Heading 1 (kecuali halaman judul)."""
    n = 0
    first_seen = False
    for p in doc.paragraphs:
        if not p.style.name.startswith("Heading 1"):
            continue
        txt = " ".join(p.text.split()).upper()
        if not first_seen:
            first_seen = True
            if txt in NO_BREAK_FIRST:
                continue
        if not txt:
            continue
        pPr = p._p.get_or_add_pPr()
        if pPr.find(qn("w:pageBreakBefore")) is not None:
            continue
        el = OxmlElement("w:pageBreakBefore")
        # schema: pageBreakBefore harus sebelum elemen lain tertentu
        pPr.insert(0, el)
        n += 1
    print(f"  struktur: {n} Heading 1 diberi page break")


def _fix_lampiran(doc):
    """Lampiran 1 Hasil Wawancara -> Lampiran 1 Komposisi Dataset."""
    n = 0
    for p in doc.paragraphs:
        t = " ".join(p.text.split())
        low = t.lower()
        if "hasil wawancara" not in low:
            continue
        new = t.replace("Hasil Wawancara", "Komposisi Dataset")
        if p.runs:
            p.runs[0].text = new
            for r in p.runs[1:]:
                r.text = ""
        n += 1
    if n:
        print(f"  struktur: {n} label 'Hasil Wawancara' -> 'Komposisi Dataset'")


def _force_black_text(doc):
    """Seragamkan warna teks jadi hitam.

    Template UMB menaruh warna abu 808080 pada banyak run Normal dan Caption
    (42+30 run). Generator kita menyalin format itu lewat replace_para_text /
    add_para_after, sehingga bagian isi laporan tampak abu-acak. Warna eksplisit
    selain hitam hanya dipertahankan untuk header tabel (kuning muda, dibuat
    generator sendiri di set_table_header) dan Heading 1 'HALAMAN JUDUL' putih
    (font putih dengan latar gelap halaman judul template).
    """
    WHITE_H = {"HALAMAN JUDUL"}
    n = 0
    for p in doc.paragraphs:
        is_white_h = (p.style.name.startswith("Heading 1")
                      and " ".join(p.text.split()).upper() in WHITE_H)
        if is_white_h:
            continue
        for r in p.runs:
            if not r.text.strip():
                continue
            try:
                c = r.font.color
                if c is not None and c.rgb is not None and str(c.rgb) != "000000":
                    r.font.color.rgb = RGBColor(0, 0, 0)
                    n += 1
            except Exception:
                pass
    # tabel: warna teks sel non-header yang menyimpang -> hitam
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for r in p.runs:
                        try:
                            c = r.font.color
                            if c is not None and c.rgb is not None and str(c.rgb) not in ("000000", "FFFFFF"):
                                r.font.color.rgb = RGBColor(0, 0, 0)
                                n += 1
                        except Exception:
                            pass
    print(f"  struktur: {n} run diseragamkan ke hitam")


def _add_page_number_footer(doc):
    """Nomor halaman di footer untuk tiap section.

    Template UMB punya 2 section: section halaman depan (lowerRoman) dan section
    isi. Footer1.xml kosong dan section isi tidak punya footerReference sama
    sekali -> laporan tidak bernomor halaman. Di sini tiap section diputus link
    ke section sebelumnya, diberi footer sendiri, lalu diisi field PAGE.
    """
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    n = 0
    for s in doc.sections:
        s.footer.is_linked_to_previous = False
        ftr = s.footer
        p = ftr.paragraphs[0] if ftr.paragraphs else ftr.add_paragraph()
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.font.size = Pt(11)
        run.font.name = FONT
        fld_begin = OxmlElement("w:fldChar"); fld_begin.set(qn("w:fldCharType"), "begin")
        instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = " PAGE "
        fld_sep = OxmlElement("w:fldChar"); fld_sep.set(qn("w:fldCharType"), "separate")
        fld_end = OxmlElement("w:fldChar"); fld_end.set(qn("w:fldCharType"), "end")
        run._r.append(fld_begin); run._r.append(instr); run._r.append(fld_sep); run._r.append(fld_end)
        n += 1
    print(f"  struktur: {n} footer diberi nomor halaman (field PAGE)")


def _ensure_footer_refs(doc):
    """Pastikan SETIAP sectPr punya w:footerReference ke part footer-nya sendiri.

    python-docx membuat part footer baru tapi tidak selalu menuliskan
    footerReference ke sectPr terakhir (sectPr body). Akibatnya footer ada di
    paket tapi tidak dipakai Word -> nomor halaman hilang di section isi.
    """
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    n = 0
    for s in doc.sections:
        sectPr = s._sectPr
        ftr = s.footer
        part = ftr.part
        rid = None
        for rId, rel in s.part.rels.items():
            if rel.reltype == RT.FOOTER and rel.target_part is part:
                rid = rId
                break
        if rid is None:
            rid = s.part.relate_to(part, RT.FOOTER)
        for el in sectPr.findall(qn("w:footerReference")):
            if el.get(qn("w:type")) in (None, "default"):
                sectPr.remove(el)
        ref = OxmlElement("w:footerReference")
        ref.set(qn("w:type"), "default")
        ref.set("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id", rid)
        sectPr.insert(0, ref)
        n += 1
    print(f"  struktur: {n} footerReference dipastikan ada di sectPr")


def build(doc):
    _drop_sdt(doc)
    _drop_empty(doc)
    _page_break_headings(doc)
    _fix_lampiran(doc)
    _force_black_text(doc)
    _add_page_number_footer(doc)
    _ensure_footer_refs(doc)


def fix_lampiran(doc):
    """Dipanggil SEBELUM build_lists: daftar isi & daftar lampiran dibangun dari
    teks heading/caption, jadi label harus sudah benar saat itu."""
    _fix_lampiran(doc)
