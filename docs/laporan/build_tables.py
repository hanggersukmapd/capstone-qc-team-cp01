# -*- coding: utf-8 -*-
"""Bagian 4 — tabel 3.1 & 4.1, gambar 4.5, orkestrasi, simpan.

Dipanggil di akhir build_laporan.py.
"""
import copy
import re
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph


def _insert_after(anchor_el, new_el):
    anchor_el.addnext(new_el)


def build(doc, paras, helpers):
    find_heading = helpers["find_heading"]
    replace_para_text = helpers["replace_para_text"]
    add_para_after = helpers["add_para_after"]
    set_image = helpers["set_image"]
    set_cell_text = helpers["set_cell_text"]
    shade = helpers["shade"]
    set_table_header = helpers["set_table_header"]
    FIG = helpers["FIG"]
    chain = helpers["chain"]
    B = helpers["B"]

    def make_table(anchor_p, headers, rows, widths, caption=None, fontsize=10):
        """Buat tabel setelah anchor_p. Kembalikan element tabel."""
        t = doc.add_table(rows=1, cols=len(headers))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_header(t, headers)
        for r in rows:
            cells = t.add_row().cells
            for j, val in enumerate(r):
                set_cell_text(cells[j], str(val), size=fontsize,
                              align=WD_ALIGN_PARAGRAPH.LEFT if j != 0 else WD_ALIGN_PARAGRAPH.CENTER)
        # lebar kolom
        for row in t.rows:
            for j, w in enumerate(widths):
                row.cells[j].width = Cm(w)
        # pindahkan tabel tepat setelah anchor
        anchor_p._p.addnext(t._tbl)
        # beri jarak setelah tabel: paragraf kosong
        spacer = copy.deepcopy(anchor_p._p)
        t._tbl.addnext(spacer)
        sp = Paragraph(spacer, anchor_p._parent)
        for r in list(sp.runs):
            r._r.getparent().remove(r._r)
        sp.paragraph_format.space_after = Pt(6)
        return t

    def find_para(substr, start=0, min_idx=None):
        """Cari paragraf memuat substr; lewati gaya 'table of figures' (daftar isi).

        Normalisasi celah "4. 1" -> "4.1" supaya caption template (field SEQ,
        teks statis "Tabel 4. ") tetap ketemu apa pun versi spasi di substr.
        """
        lo = 0 if min_idx is None else min_idx
        want = re.sub(r"(\d)\. (\d)", r"\1.\2", substr)
        for k in range(lo, len(paras)):
            p = paras[k]
            if p.style.name.startswith(("Heading", "table")):
                continue
            if want in re.sub(r"(\d)\. (\d)", r"\1.\2", p.text):
                return p
        raise KeyError(substr)

    # ---------------------------------------------------------------
    # Tabel 3.1 — komposisi data (setelah paragraf "Rincian komposisi ... Tabel 3.1")
    # ---------------------------------------------------------------
    anchor = find_para("Rincian komposisi per part")
    cap = add_para_after(anchor, "Tabel 3.1 Komposisi Data Penelitian", size=11,
                         align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    for r in list(cap.runs):
        r.bold = True
    rows31 = [
        ("1", "short_shot", "D1", "Kritis", "174", "92", "266"),
        ("2", "flash", "D2", "Mayor", "0", "161", "161"),
        ("3", "silver_streak", "D3", "Minor", "260", "0", "260"),
        ("4", "filter_media_over", "D4", "Mayor", "0", "67", "67"),
        ("5", "minus_collar", "D5", "Kritis", "0", "235", "235"),
        ("-", "OK (tanpa cacat)", "-", "-", "880", "365", "1.245"),
        ("", "Total", "", "", "1.314", "920", "2.234"),
    ]
    make_table(cap,
               ["No", "Kelas", "Kode", "Severity", "Grille", "UPPR-CVR", "Jumlah"],
               rows31, [1.2, 4.0, 1.3, 2.0, 2.0, 2.4, 2.0])

    # ---------------------------------------------------------------
    # Gambar 4.5 + Tabel 4.1 di sub-bab Pengujian
    # ---------------------------------------------------------------
    # paragraf kedua hasil chain ("Hasil pengujian model ... Tabel 4.1")
    anchor45 = find_para("Hasil pengujian model dan sistem dirangkum pada Tabel 4.1")

    # Gambar 4.5 (image + caption) setelah anchor45
    img_p = add_para_after(anchor45, "", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    img_p.add_run().add_picture(str(FIG / "gambar_4_5_kiosk_keterangan.png"), width=Cm(15.0))
    add_para_after(img_p, "Gambar 4.5 Panel Keterangan Hasil Deteksi", size=11,
                   align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10, style="Caption")

    # Tabel 4.1 — ganti gambar placeholder template (paragraf img setelah caption "Tabel 4.1")
    cap41 = find_para("Tabel 4.1 Hasil Pengujian dan Evaluasi Produk")
    # hapus paragraf gambar placeholder tepat setelah caption (jika ada)
    nxt = cap41._p.getnext()
    while nxt is not None and nxt.tag == qn("w:p"):
        if nxt.findall(".//" + qn("w:drawing")):
            after = nxt.getnext()
            nxt.getparent().remove(nxt)
            nxt = after
        else:
            break

    rows41 = [
        ("1", "Kontrak data", "5 kelas cacat + 1 OK konsisten di constants/data.yaml/kb/UI", "Lolos"),
        ("2", "Mesin aturan", "Verdict dapat ditelusuri ke aturan; skor 0-100; cap sesuai kategori", "Lolos"),
        ("3", "Pencarian hibrida", "BM25 + dense + RRF atas 15 berkas basis pengetahuan", "Lolos"),
        ("4", "Antarmuka kiosk", "Verdict, panel keterangan, dan angka agregat tampil benar", "Lolos"),
        ("5", "Konsistensi angka", "Total = OK + NG pada seluruh tampilan", "Lolos"),
        ("6", "Model klasifikasi", "Checkpoint dinilai tidak memuat bobot dengan benar (keluaran tidak bermakna)", "Temuan - perbaikan"),
        ("7", "Metrik model (uji)", "Akurasi/presisi/recall/F1 belum dapat dilaporkan sahih akibat butir 6", "Tertunda"),
    ]
    make_table(cap41, ["No", "Aspek Uji", "Skenario / Hasil", "Status"],
               rows41, [1.2, 3.6, 9.2, 3.0])

    # ---------------------------------------------------------------
    # Simpan
    # ---------------------------------------------------------------
    OUT = helpers["OUT"]
    doc.save(str(OUT))
    print("SAVED:", OUT)
    return OUT