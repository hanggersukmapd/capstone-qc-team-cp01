# -*- coding: utf-8 -*-
"""rev4 -> rev5.

1. Buang tanda merah Bu Dhanny (C00000) -> hitam normal.
2. Tambah subbab "1.2 Identifikasi Masalah"; subbab lain digeser ke 1.3..1.6.
3. Rujukan silang "Subbab 1.3" -> "Subbab 1.4".
4. DAFTAR ISI: sisipkan baris 1.2 Identifikasi Masalah + renumber.
"""
import copy
import shutil
from pathlib import Path

import docx
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "proposals/guide_captsone/PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261217_rev4.docx"
DST = SRC.with_name("PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261219_rev5.docx")

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
RED = "C00000"


def qn(t):
    return f"{{{W}}}{t}"


def strip_red(p):
    hit = 0
    for r in p.runs:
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


HEAD_ID = "1.2 Identifikasi Masalah"
ID_INTRO = "Permasalahan yang melatari penelitian ini dapat diidentifikasi sebagai berikut."
ID_ITEMS = [
    "Keputusan mutu yang tidak konsisten. Inspeksi visual manual bergantung pada kelelahan, "
    "pencahayaan, dan selisih patokan antaroperator, sehingga keputusan diterima, diperiksa ulang, "
    "atau ditolak terhadap produk yang sama bisa berbeda dan sukar dipertanggungjawabkan.",

    "Alasan keputusan yang sulit dipahami operator. Keluaran model klasifikasi berupa kotak "
    "pembatas atau angka keyakinan sulit dimaknai tanpa latar belakang teknis, padahal keputusan "
    "mutu menuntut alasan yang bisa dijelaskan dalam satu layar.",

    "Keputusan model yang lepas dari konteks proses. Keputusan yang tidak disertai pengetahuan "
    "proses (penyebab dan tindakan perbaikan) belum memadai untuk menopang pengambilan keputusan "
    "operator di lantai produksi.",

    "Keputusan yang tidak tercatat terstruktur. Inspeksi manual menghasilkan keputusan yang tidak "
    "tercatat rapi, sehingga perbandingan antar-shift dan audit keputusan mutu menjadi sulit.",

    "Data citra yang belum seragam. Arsip citra produksi tersebar pada penamaan folder lapangan "
    "yang belum seragam, sehingga dibutuhkan satu kontrak data yang menyamakan taksonomi keempat "
    "kelas cacat dan satu kelas OK di seluruh berkas.",

    "Sebaran kelas yang timpang. Minus collar dan flash mendominasi, sedangkan filter media over "
    "hanya 67 citra dari 555 citra NG, sehingga performa kelas tersepi berisiko terabaikan bila "
    "hanya diukur agregat.",
]


def clone_par(tpl_par, text):
    new_p = copy.deepcopy(tpl_par._p)
    for k in (f"{{{W14}}}paraId", f"{{{W14}}}textId"):
        new_p.attrib.pop(k, None)
    for bm in new_p.findall(qn("bookmarkStart")) + new_p.findall(qn("bookmarkEnd")):
        new_p.remove(bm)
    runs = new_p.findall(qn("r"))
    if runs:
        r0 = runs[0]
        for r in runs[1:]:
            new_p.remove(r)
        ts = r0.findall(qn("t"))
        if ts:
            ts[0].text = text
            for extra in ts[1:]:
                r0.remove(extra)
        else:
            t = etree.SubElement(r0, qn("t"))
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            t.text = text
    return new_p


def main():
    shutil.copy2(SRC, DST)
    d = docx.Document(str(DST))

    n_red = sum(strip_red(p) for p in d.paragraphs if RED in p._p.xml)
    print("run merah dibersihkan:", n_red)

    idx_per = next(i for i, p in enumerate(d.paragraphs)
                   if p.style.name == "Heading 2" and p.text.strip() == "1.2 Perumusan Masalah")
    head_tpl, body_tpl, item_tpl = (d.paragraphs[idx_per],
                                    d.paragraphs[idx_per + 1],
                                    d.paragraphs[idx_per + 2])

    prev = head_tpl._p.getprevious()
    new_head = clone_par(head_tpl, HEAD_ID)
    prev.addnext(new_head)
    prev = new_head

    for n, txt in enumerate([ID_INTRO] + ID_ITEMS):
        tpl = body_tpl if n == 0 else item_tpl
        el = clone_par(tpl, txt if n == 0 else f"{n}. {txt}")
        prev.addnext(el)
        prev = el

    renum = {
        "1.2 Perumusan Masalah": "1.3 Perumusan Masalah",
        "1.3 Tujuan Penelitian": "1.4 Tujuan Penelitian",
        "1.4 Batasan Masalah": "1.5 Batasan Masalah",
        "1.5 Sistematika Penulisan": "1.6 Sistematika Penulisan",
    }
    for p in d.paragraphs:
        if p.style.name == "Heading 2" and p.text.strip() in renum:
            p.runs[0].text = renum[p.text.strip()]
            for r in p.runs[1:]:
                r.text = ""

    for p in d.paragraphs:
        for r in p.runs:
            if "Subbab 1.3" in r.text:
                r.text = r.text.replace("Subbab 1.3", "Subbab 1.4")

    toc_latar = next(p for p in d.paragraphs
                     if p.style.name == "toc 2" and p.text.strip().startswith("1.1 Latar Belakang"))
    new_toc = clone_par(toc_latar, "1.2 Identifikasi Masalah")
    # clone_par membuang run tab+halaman; pastikan ada tab + nomor halaman
    r0 = new_toc.find(qn("r"))
    for extra in list(new_toc.findall(qn("r")))[1:]:
        new_toc.remove(extra)
    r0.addnext(etree.fromstring(
        f'<w:r xmlns:w="{W}"><w:tab/><w:t>2</w:t></w:r>'))
    toc_latar._p.addnext(new_toc)

    toc_map = dict(renum)
    for p in d.paragraphs:
        if p.style.name == "toc 2":
            base = p.text.split("\t")[0].strip()
            if base in toc_map and p.runs:
                p.runs[0].text = toc_map[base]

    d.save(str(DST))
    print("SAVED:", DST.name)


if __name__ == "__main__":
    main()
