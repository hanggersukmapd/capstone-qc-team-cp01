# -*- coding: utf-8 -*-
"""ARSIP — generator laporan lama (scope 2 part / 5 kelas, angka 2.234).
JANGAN dijalankan lagi: menulis LAPORAN_CAPSTONE_BAB1-5_Sukma_20261206.docx di
root project dengan angka scope lama. Dokumen hidup = proposal rev4
(1 part, 4 kelas, 920 citra).

Generate LAPORAN CAPSTONE BAB I-V (Sukma) dari template resmi UMB.

Isi: narasi Bab I-V + Tabel 4.1 + 4 gambar (3.1, 3.2, 3.3, 4.2) + 2 screenshot kiosk
(4.4 implementasi, 4.5 keterangan). Angka ditarik dari sumber nyata:
  docs/defect_taxonomy.md, src/shared/constants.py, src/ml/data.yaml, referensi_terverifikasi.md.

Jalankan: .venv/Scripts/python.exe docs/laporan/build_laporan.py
"""
import copy
import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = Path(r"C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team")
TPL = ROOT / "proposals" / "guide_captsone" / "TEMPLATE CAPSTONE TEKNIK INFORMATIKA (1).docx"
FIG = ROOT / "docs" / "laporan" / "figures"
OUT = ROOT / "LAPORAN_CAPSTONE_BAB1-5_Sukma_20261206.docx"

FONT = "Times New Roman"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def set_cell_text(cell, text, bold=False, size=11, align=None, mono=False):
    cell.text = ""
    p = cell.paragraphs[0]
    if align is not None:
        p.alignment = align
    r = p.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(size)
    r.bold = bold


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hex_fill)
    tcPr.append(sh)


def replace_para_text(p, text):
    """Ganti teks paragraf, sisakan format run pertama."""
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r.text = ""
    else:
        r = p.add_run(text)
        r.font.name = FONT
    return p


def add_para_after(p, text, size=11, bold=False, italic=False, align=None, space_after=6, style="Normal"):
    """Tambah paragraf baru SETELAH p (bukan di akhir dokumen).

    style default "Normal" — jangan warisi style anchor (bisa Heading).
    """
    new_p = copy.deepcopy(p._p)
    p._p.addnext(new_p)
    from docx.text.paragraph import Paragraph
    np_ = Paragraph(new_p, p._parent)
    # bersihkan run lama
    for r in list(np_.runs):
        r._r.getparent().remove(r._r)
    # hapus numPr/outline level warisan heading
    pPr = np_._p.find(qn("w:pPr"))
    if pPr is not None:
        for tag in ("w:numPr", "w:outlineLvl"):
            for el in pPr.findall(qn(tag)):
                pPr.remove(el)
    np_.style = style
    if align is not None:
        np_.alignment = align
    np_.paragraph_format.space_after = Pt(space_after)
    r = np_.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    return np_


def set_image(p, img_path, width_cm=14.0):
    """Ganti isi paragraf gambar: bersihkan drawing lama, tambah gambar baru terpusat."""
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for child in list(p._p):
        if child.tag != qn("w:pPr"):
            p._p.remove(child)
    run = p.add_run()
    run.add_picture(str(img_path), width=Cm(width_cm))
    return p


# ---------------------------------------------------------------------------
# Load template
# ---------------------------------------------------------------------------
doc = Document(str(TPL))
paras = doc.paragraphs


def find_heading(text_prefix, start=0):
    """Cari heading yang teksnya DIAWALI prefix (hindari 'BAB III METODE PENGEMBANGAN'
    ikut cocok saat mencari 'Metode Pengembangan')."""
    pre = text_prefix.strip().lower()
    for i in range(start, len(paras)):
        p = paras[i]
        if p.style.name.startswith("Heading") and p.text.strip().lower().startswith(pre):
            return i
    raise KeyError(text_prefix)


def img_para_after(idx, span=3):
    """Kembalikan paragraf berisi gambar dalam rentang idx+1..idx+span."""
    for k in range(idx + 1, min(idx + 1 + span, len(paras))):
        if paras[k]._p.findall(".//" + qn("w:drawing")):
            return paras[k]
    raise KeyError(f"gambar setelah paragraf {idx} tidak ditemukan")


# ---------------------------------------------------------------------------
# Data / fakta
# ---------------------------------------------------------------------------
DATA_KELAS = [
    ("short_shot", "D1", "Dimensional", "kritis", "266", "Grille 174 + UPPR-CVR 92"),
    ("flash", "D2", "Dimensional", "mayor", "161", "UPPR-CVR 161"),
    ("silver_streak", "D3", "Surface", "minor", "260", "Grille 260"),
    ("filter_media_over", "D4", "Dimensional", "mayor", "67", "UPPR-CVR 67"),
    ("minus_collar", "D5", "Dimensional", "kritis", "235", "UPPR-CVR 235"),
    ("OK", "-", "-", "none", "1.245", "Grille 880 + UPPR-CVR 365"),
]
TOTAL_NG = 989
TOTAL_OK = 1245
TOTAL_IMG = 2234


def set_table_header(table, headers, widths=None):
    row = table.rows[0]
    for j, h in enumerate(headers):
        set_cell_text(row.cells[j], h, bold=True, size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
        shade(row.cells[j], "173A5E")
        for run in row.cells[j].paragraphs[0].runs:
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    # judul ulang di halaman baru
    trPr = row._tr.get_or_add_trPr()
    hdr = OxmlElement("w:tblHeader")
    trPr.append(hdr)


# ---------------------------------------------------------------------------
# 1. Bab I
# ---------------------------------------------------------------------------
i = find_heading("BAB I")
# 1.1 Latar Belakang
j = find_heading("Latar Belakang", i)
replace_para_text(paras[j + 1],
    "Industri manufaktur plastik menuntut konsistensi mutu pada setiap produk yang keluar dari "
    "mesin injection molding. Pada proses injeksi, cacat fisik seperti short shot (material tidak "
    "mengisi penuh rongga cetakan), flash (kelebihan material pada garis pemisah cetakan), silver "
    "streak (garis keperakan akibat kelembapan), filter media over, dan minus collar merupakan "
    "penyebab utama produk ditolak. Inspeksi visual yang dilakukan operator secara manual memang "
    "mampu mendeteksi cacat secara kasat mata, namun hasilnya sangat dipengaruhi kelelahan, "
    "pencahayaan, dan selisih standar antaroperator, sehingga keputusan diterima, diperiksa ulang, "
    "atau ditolak menjadi tidak konsisten dan sulit dipertanggungjawabkan.")
add_para_after(
    paras[j + 1],
    "Kemajuan computer vision memberikan peluang untuk membantu proses inspeksi tersebut. "
    "Model klasifikasi berbasis deep learning dapat mengenali pola cacat dari citra secara cepat "
    "dan konsisten. Namun, adopsi di lantai produksi sering terhambat oleh dua hal. Pertama, "
    "model yang hanya mengeluarkan kotak pembatas (bounding box) sulit dijelaskan kepada operator "
    "mengapa sebuah produk diputuskan cacat. Kedua, keputusan model tanpa konteks pengetahuan "
    "proses (penyebab dan tindakan perbaikan) tidak cukup untuk membantu pengambilan keputusan "
    "operator di lapangan.",
)

# 1.2 Identifikasi Permasalahan
j = find_heading("Identifikasi Permasalahan", i)
replace_para_text(paras[j + 1],
    "Berdasarkan kondisi di atas, masalah utama yang ditemukan adalah: (1) inspeksi manual tidak "
    "konsisten dan lambat pada volume produksi tinggi; (2) belum tersedia sistem yang mengubah "
    "keluaran model menjadi keputusan terpadu (diterima, diperiksa ulang, ditolak) beserta "
    "penjelasannya; dan (3) pengetahuan tentang penyebab serta tindakan perbaikan cacat tersebar "
    "tidak terstruktur sehingga tidak dapat dipakai ulang saat inspeksi berlangsung. Sistem yang "
    "dikembangkan perlu menyatukan ketiganya dalam satu antarmuka yang dapat dioperasikan "
    "operator tanpa latar belakang teknis.")

# 1.3 Tujuan
j = find_heading("Tujuan Pengembangan", i)
replace_para_text(paras[j + 1],
    "Tujuan pengembangan Capstone ini adalah membangun sistem inspeksi mutu yang: (a) menerima "
    "citra produk dari kamera dan mengklasifikasikannya ke dalam lima kelas cacat dan satu kelas "
    "OK; (b) menerjemahkan hasil klasifikasi menjadi skor 0-100 dan keputusan ACCEPT/REVIEW/REJECT "
    "melalui mesin aturan yang dapat dijelaskan; (c) menyajikan rekomendasi penyebab dan tindakan "
    "perbaikan dari basis pengetahuan menggunakan pendekatan RAG (Retrieval-Augmented Generation) "
    "berbasis LLM lokal; dan (d) menampilkan seluruh hasil dalam antarmuka kiosk yang ringkas "
    "untuk operator.")

# 1.4 Manfaat
j = find_heading("Manfaat", i)
replace_para_text(paras[j + 1],
    "Manfaat bagi operator adalah keputusan inspeksi yang konsisten dan lebih cepat disertai alasan "
    "yang mudah dipahami. Manfaat bagi supervisor dan manajer mutu adalah rekaman keputusan dan "
    "penjelasannya yang dapat diaudit, sehingga tren jenis cacat dan tingkat penolakan dapat "
    "dipantau. Manfaat akademik adalah penerapan integrasi computer vision, mesin aturan, dan RAG "
    "dalam satu sistem yang diuji pada data produksi nyata.")

# 1.5 Ruang Lingkup dan Batasan
j = find_heading("Ruang Lingkup", i)
replace_para_text(paras[j + 1],
    "Ruang lingkup: sistem dibatasi pada klasifikasi citra tingkat gambar (image-level), yaitu "
    "menentukan kelas cacat dari satu citra produk, bukan lokalisasi piksel presisi. Kelas yang "
    "dipakai lima cacat (short shot, flash, silver streak, filter media over, minus collar) dan "
    "satu kelas OK, diambil dari dua part produksi (GRILLE ROOM VENT ASSY dan UPPR-CVR LWR-CVR) "
    "dengan total 2.234 citra (989 NG dan 1.245 OK). Pengembangan berfokus pada lapisan antarmuka, "
    "pemrosesan data, dan aturan keputusan yang diintegrasikan dengan model computer vision dan "
    "basis pengetahuan yang disediakan tim. Penggantian/perbaikan checkpoint model yang bermasalah "
    "merupakan batasan yang dijelaskan pada Bab IV.")

# 1.6 Target Luaran
j = find_heading("Target Luaran", i)
replace_para_text(paras[j + 1],
    "Target luaran Capstone terdiri atas tiga komponen: (1) produk berupa antarmuka kiosk inspeksi "
    "yang berjalan dan terdokumentasi; (2) laporan teknis lima bab (dokumen ini); dan (3) karya "
    "ilmiah awal berupa artikel yang merangkum metode dan temuan, bukan ringkasan laporan. Produk "
    "harus dapat menerima citra, menampilkan keputusan dan penjelasannya, serta menampilkan "
    "rekomendasi berbasis basis pengetahuan.")

# ---------------------------------------------------------------------------
# Isi halaman judul (cover) — ganti placeholder
# ---------------------------------------------------------------------------
COVER = {
    "JUDUL CAPSTONE": ("SISTEM INSPEKSI VISUAL OTOMATIS BERBASIS DINOv2 DAN "
                       "RETRIEVAL-AUGMENTED GENERATION UNTUK KLASIFIKASI CACAT "
                       "PRODUK INJECTION MOLDING"),
    "NAMA MAHASISWA": "Hangger Sukma Prima Darsono",
    "NIM": "41522010226",
}
for _p in doc.paragraphs:
    _t = _p.text.strip()
    if _t in COVER:
        replace_para_text(_p, COVER[_t])
    # Kata Pengantar — nama pembimbing + buang baris instruksi template
    elif _t.startswith("....(Nama Dosen Pembimbing)"):
        replace_para_text(
            _p,
            "Dr. Hadi Santoso, S.Kom., M.Kom. selaku Dosen Pembimbing yang telah menyediakan "
            "waktu, tenaga, dan pikiran untuk mengarahkan saya dalam penyusunan Capstone "
            "Project ini;")
    elif _t.startswith("... dan seterusnya menurut penulis"):
        _p._p.getparent().remove(_p._p)

print("Bab I ok")

# ---------------------------------------------------------------------------
# Bersihkan sisa instruksi template yang tidak dipakai
# ---------------------------------------------------------------------------
LEFTOVERS = [
    "Contoh:",
    "2.1.1 Presensi",
    "2.1.2 Face Recognition",
    "Nama Belakang, N. (Tahun). Judul artikel jurnal ditulis dengan huruf kecil",
    "Nama Belakang, N. (Tahun). Judul buku ditulis miring",
    "Daftar Pustaka disusun menggunakan format APA edisi ketujuh",
]
for _p in list(doc.paragraphs):
    _t = _p.text.strip()
    if any(_t.startswith(x) or _t == x for x in LEFTOVERS):
        _p._p.getparent().remove(_p._p)

# ---------------------------------------------------------------------------
# Orkestrasi Bab II-V + tabel + gambar + simpan
# ---------------------------------------------------------------------------
import importlib.util


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_b23 = _load("build_bab2_3", str(Path(__file__).with_name("build_bab2_3.py")))
_b45 = _load("build_bab4_5", str(Path(__file__).with_name("build_bab4_5.py")))
_bt = _load("build_tables", str(Path(__file__).with_name("build_tables.py")))
_bfm = _load("build_frontmatter", str(Path(__file__).with_name("build_frontmatter.py")))

helpers = dict(
    find_heading=find_heading,
    img_para_after=img_para_after,
    replace_para_text=replace_para_text,
    add_para_after=add_para_after,
    set_image=set_image,
    set_cell_text=set_cell_text,
    shade=shade,
    set_table_header=set_table_header,
    FIG=FIG,
    OUT=OUT,
)

# re-load paras AFTER Bab I (add_para_after inserted new elements; list stale)
paras = doc.paragraphs
r23 = _b23.build(doc, paras, helpers)
helpers["chain"] = r23["chain"]
helpers["B"] = r23["B"]
paras = doc.paragraphs
_b45.build(doc, paras, helpers)

# ---- tutup celah struktur UTS (rumusan masalah, tujuan, tabel 2.1/3.2/3.3,
# kerangka pemikiran, metrik, hasil awal, dashboard, daftar pustaka gabungan)
paras = doc.paragraphs
_gaps = _load("build_uts_gaps", str(Path(__file__).with_name("build_uts_gaps.py")))
_gaps.build(doc, paras, helpers)
_gaps.renumber(doc)

# ---- halaman depan: abstrak, abstract, kata kunci, identitas
_bfm.build(doc, doc.paragraphs, helpers)

# ---- daftar tabel/gambar/lampiran: bangun ulang dari caption nyata
# (dijalankan SETELAH build_tables, sebab build_tables menambah caption
# Tabel 3.1 dan Gambar 4.5 yang harus ikut tertangkap)
_bt.build(doc, doc.paragraphs, helpers)
# label lampiran harus sudah benar SEBELUM daftar isi/lampiran dibangun
_bs = _load("build_structure", str(Path(__file__).with_name("build_structure.py")))
_bs.fix_lampiran(doc)
_bl = _load("build_lists", str(Path(__file__).with_name("build_lists.py")))
_bl.build(doc, doc.paragraphs, helpers)

# ---- rapikan struktur: buang TOC ganda, heading kosong, page break per bab
_bs.build(doc)

out_path = str(OUT)
doc.save(out_path)          # simpan ulang SETELAH daftar dibangun
print("FINAL SAVE:", out_path)
