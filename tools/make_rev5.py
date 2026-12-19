# -*- coding: utf-8 -*-
"""rev4 -> rev5.

Yang dikerjakan:
  1. Terapkan revisi Bu Dhanny: 7 paragraf bertanda merah (warna C00000)
     dijadikan teks hitam normal (bold/italic ikut dilepas).
  2. Tambah subbab baru "1.2 Identifikasi Masalah" (struktur mengikuti
     contoh R1: Identifikasi -> Perumusan -> Tujuan -> Batasan -> Sistematika).
     Subbab sesudahnya digeser nomornya: 1.2->1.3, 1.3->1.4, 1.4->1.5, 1.5->1.6.
  3. Perbaiki rujukan silang "Subbab 1.3" (Tujuan) -> "Subbab 1.4".
  4. Tambah satu baris "1.2 Identifikasi Masalah" di DAFTAR ISI (teks statis).
"""
import shutil
from pathlib import Path

import docx
from docx.shared import Pt
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "proposals/guide_captsone/PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261217_rev4.docx"
DST = SRC.with_name("PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261219_rev5.docx")

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
RED = "C00000"


def qn(tag):
    return f"{{{W}}}{tag}"


# ============================================================
# 1. Buang warna/bold/italic dari paragraf merah
# ============================================================
def strip_red(par):
    hit = 0
    for r in par.runs:
        rpr = r._r.find(qn("rPr"))
        if rpr is None:
            continue
        col = rpr.find(qn("color"))
        if col is None or col.get(qn("val")) != RED:
            continue
        hit += 1
        rpr.remove(col)
        for tag in ("b", "bCs", "i", "iCs"):
            e = rpr.find(qn(tag))
            if e is not None:
                rpr.remove(e)
    return hit


# ============================================================
# 2. Identifikasi Masalah — paragraf baru setelah Latar Belakang
# ============================================================
HEAD_ID = "1.2 Identifikasi Masalah"
ID_INTRO = (
    "Berdasarkan latar belakang yang telah diuraikan, dapat diidentifikasi beberapa "
    "permasalahan utama sebagai berikut:"
)
ID_ITEMS = [
    "Keputusan mutu yang tidak konsisten. Inspeksi visual manual amat bergantung pada "
    "kelelahan, pencahayaan, dan selisih patokan antaroperator, sehingga keputusan "
    "diterima, diperiksa ulang, atau ditolak terhadap produk yang sama bisa berbeda-beda "
    "dan sukar dipertanggungjawabkan.",

    "Verdict model yang tidak menjelaskan alasan. Keluaran model klasifikasi berupa "
    "kotak pembatas atau angka keyakinan sulit dimaknai operator tanpa latar belakang "
    "teknis, padahal keputusan mutu menuntut alasan yang bisa dipahami.",

    "Keputusan model yang lepas dari konteks proses. Keputusan yang tidak disertai "
    "pengetahuan proses (penyebab dan tindakan perbaikan) belum memadai untuk menopang "
    "pengambilan keputusan operator di lantai produksi.",

    "Keputusan yang tidak tercatat secara terstruktur. Inspeksi manual hanya menghasilkan "
    "keputusan yang tidak tercatat rapi, sehingga perbandingan antar-shift dan audit "
    "keputusan mutu menjadi sulit dilakukan.",

    "Data citra yang belum seragam. Arsip citra produksi tersebar pada penamaan folder "
    "lapangan yang belum seragam, sehingga dibutuhkan satu kontrak data yang menyamakan "
    "taksonomi keempat kelas cacat dan satu kelas OK di seluruh berkas.",

    "Sebaran kelas yang timpang. Minus collar dan flash mendominasi, sedangkan filter "
    "media over hanya 67 citra dari 555 citra NG, sehingga performa kelas tersepi "
    "berisiko terabaikan bila hanya diukur agregat.",
]
ID_CLOSE = (
    "Identifikasi tersebut mengarah pada rumusan masalah penelitian berikut."
)


def make_par_like(template_par, text):
    """Salin kerangka paragraf (pPr + rPr run) dari template, ganti teksnya."""
    new_p = etree.SubElement(template_par._p.getparent(), qn("p"))
    # pPr
    tpl_ppr = template_par._p.find(qn("pPr"))
    if tpl_ppr is not None:
        new_p.append(etree.fromstring(etree.tostring(tpl_ppr)))
    # run pertama: rPr template + teks baru (tanpa komentar, tanpa revisi)
    tpl_run = template_par.runs[0]._r
    new_r = etree.SubElement(new_p, qn("r"))
    tpl_rpr = tpl_run.find(qn("rPr"))
    if tpl_rpr is not None:
        new_r.append(etree.fromstring(etree.tostring(tpl_rpr)))
        rpr = new_r.find(qn("rPr"))
        for c in rpr.findall(qn("color")):
            rpr.remove(c)
    t = etree.SubElement(new_r, qn("t"))
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = text
    return new_p


def make_heading_like(template_par, text):
    new_p = etree.SubElement(template_par._p.getparent(), qn("p"))
    tpl_ppr = template_par._p.find(qn("pPr"))
    if tpl_ppr is not None:
        new_p.append(etree.fromstring(etree.tostring(tpl_ppr)))
    # buang bookmark dari pPr? bookmark bukan di pPr, aman.
    r = etree.SubElement(new_p, qn("r"))
    t = etree.SubElement(r, qn("t"))
    t.text = text
    return new_p


def main():
    shutil.copy2(SRC, DST)
    d = docx.Document(str(DST))
    ps = d.paragraphs

    # ---------- 1. bersihkan catatan merah ----------
    n_red = 0
    for p in ps:
        if p._p.xml.count(RED):
            n_red += strip_red(p)
    print("paragraf merah dibersihkan:", n_red)

    # ---------- 2. sisipkan Identifikasi Masalah sebelum "1.2 Perumusan Masalah" ----------
    idx_perumusan = next(i for i, p in enumerate(d.paragraphs)
                         if p.style.name == "Heading 2" and p.text.strip() == "1.2 Perumusan Masalah")
    head_tpl = d.paragraphs[idx_perumusan]
    body_tpl = d.paragraphs[idx_perumusan + 1]   # "Uraian latar belakang ..."
    item_tpl = d.paragraphs[idx_perumusan + 2]   # "1. Bagaimana ..."

    anchor = head_tpl._p
    # heading baru (sebelum Perumusan)
    new_head = make_heading_like(head_tpl, HEAD_ID)
    anchor.addprevious(new_head)

    # intro + item + penutup
    cur = anchor
    prev = new_head
    intro = make_par_like(body_tpl, ID_INTRO)
    prev.addnext(intro)
    prev = intro
    for txt in ID_ITEMS:
        par = make_par_like(item_tpl, txt)
        prev.addnext(par)
        prev = par
    close = make_par_like(body_tpl, ID_CLOSE)
    prev.addnext(close)

    # ---------- 3. renumber subbab sesudahnya ----------
    renum = {
        "1.2 Perumusan Masalah": "1.3 Perumusan Masalah",
        "1.3 Tujuan Penelitian": "1.4 Tujuan Penelitian",
        "1.4 Batasan Masalah": "1.5 Batasan Masalah",
        "1.5 Sistematika Penulisan": "1.6 Sistematika Penulisan",
    }
    for p in d.paragraphs:
        if p.style.name == "Heading 2" and p.text.strip() in renum:
            new_txt = renum[p.text.strip()]
            # ganti teks di run pertama, kosongkan sisanya
            if p.runs:
                p.runs[0].text = new_txt
                for r in p.runs[1:]:
                    r.text = ""
            else:
                p.add_run(new_txt)

    # ---------- 4. rujukan silang "Subbab 1.3" -> "Subbab 1.4" ----------
    for p in d.paragraphs:
        if "Subbab 1.3" in p.text:
            for r in p.runs:
                if "Subbab 1.3" in r.text:
                    r.text = r.text.replace("Subbab 1.3", "Subbab 1.4")

    # ---------- 5. DAFTAR ISI: sisipkan baris 1.2 Identifikasi Masalah ----------
    toc_idx = next(i for i, p in enumerate(d.paragraphs) if p.text.strip() == "DAFTAR ISI")
    toc_latar = None
    for p in d.paragraphs[toc_idx:]:
        if p.style.name == "toc 2" and p.text.strip().startswith("1.1 Latar Belakang"):
            toc_latar = p
            break
    if toc_latar is not None:
        # klon paragraf TOC
        new_p = etree.fromstring(etree.tostring(toc_latar._p))
        # ganti teks: run 0 = judul, run terakhir = nomor halaman
        ts = new_p.findall(".//" + qn("t"))
        if len(ts) >= 2:
            ts[0].text = "1.2 Identifikasi Masalah"
            ts[-1].text = "2"
        toc_latar._p.addnext(new_p)
        # update nomor subbab di TOC (Perumusan .. Sistematika)
        toc_map = {
            "1.2 Perumusan Masalah": "1.3 Perumusan Masalah",
            "1.3 Tujuan Penelitian": "1.4 Tujuan Penelitian",
            "1.4 Batasan Masalah": "1.5 Batasan Masalah",
            "1.5 Sistematika Penulisan": "1.6 Sistematika Penulisan",
        }
        for p in d.paragraphs:
            if p.style.name == "toc 2":
                base = p.text.split("\t")[0].strip()
                if base in toc_map and p.runs:
                    p.runs[0].text = toc_map[base]

    d.save(str(DST))
    print("SAVED:", DST.name)


if __name__ == "__main__":
    main()
