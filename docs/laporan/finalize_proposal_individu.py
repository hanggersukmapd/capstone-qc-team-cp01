"""Finalisasi PROPOSAL_CAPSTONE individu (4 bab) atas nama Hangger Sukma Prima Darsono.

- Isi 2x (Nama Mahasiswa) -> nama lengkap
- Isi nama Rektor / Dekan / Kaprodi di KATA PENGANTAR
- Isi tabel persetujuan: Dosen Pembimbing (Hadi, NIDN 0225067701) &
  Dosen Pengampu (Dhanny, NUPTK 4160757658230163)
- Samakan istilah "Laporan Capstone Project" -> "Proposal Penelitian" di front matter
- Simpan sebagai berkas BARU; berkas asli tidak disentuh.
"""
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SRC = Path("proposals/guide_captsone/PROPOSAL_CAPSTONE_Sukma_20261214.docx")
DST = Path("proposals/guide_captsone/PROPOSAL_CAPSTONE_HanggerSukmaPrimaDarsono_41522010226_20261215.docx")

NAMA = "Hangger Sukma Prima Darsono"
REKTOR = "Prof. Dr. Ir. Andi Adriansyah, M.Eng. selaku Rektor Universitas Mercu Buana"
DEKAN = "Dr. Bambang Jokonowo, S.Si., M.T.I. selaku Dekan Fakultas Ilmu Komputer"
KAPRODI = "Dr. Sulis Sandiwarno, S.Kom., M.Kom. selaku Ketua Program Studi Teknik Informatika"
PEMBIMBING = ("Dr. Ir. Hadi Santoso, S.Kom., M.Kom.", "NIDN: 0225067701")
PENGAMPU = ("Dhanny Permatasari Putri, S.Kom., M.T.", "NUPTK: 4160757658230163")


def set_par_text(par, text):
    """Ganti teks paragraf, pertahankan format run pertama."""
    if not par.runs:
        par.add_run(text)
        return
    par.runs[0].text = text
    for r in par.runs[1:]:
        r.text = ""


def set_cell(cell, lines):
    """Isi cell multi-baris, pertahankan format run pertama tiap paragraf."""
    pars = cell.paragraphs
    for i, line in enumerate(lines):
        if i < len(pars):
            set_par_text(pars[i], line)
        else:
            par = cell.add_paragraph()
            par.add_run(line)


def replace_prefix(par, old, new, limit=None):
    if old in par.text:
        t = par.text.replace(old, new) if limit is None else par.text.replace(old, new, limit)
        set_par_text(par, t)
        return True
    return False


def main():
    doc = Document(str(SRC))
    changed = []

    for i, par in enumerate(doc.paragraphs):
        t = par.text.strip()
        if t == "(Nama Mahasiswa)":
            set_par_text(par, NAMA)
            changed.append(f"P{i} nama")
        elif t.startswith("....(Nama Rektor)"):
            set_par_text(par, REKTOR)
            changed.append(f"P{i} rektor")
        elif t.startswith("....(Nama Dekan"):
            set_par_text(par, DEKAN)
            changed.append(f"P{i} dekan")
        elif t.startswith("....(Nama Kaprodi)"):
            set_par_text(par, KAPRODI)
            changed.append(f"P{i} kaprodi")
        elif "Laporan Capstone Project" in par.text and i < 60:
            replace_prefix(par, "Laporan Capstone Project", "Proposal Penelitian")
            changed.append(f"P{i} istilah")

    tbl = doc.tables[2]
    row = tbl.rows[0]
    for ci, (nama, id_line) in ((0, PEMBIMBING), (1, PENGAMPU)):
        cell = row.cells[ci]
        for par in cell.paragraphs:
            txt = par.text.strip()
            if txt == "(Nama dan Gelar)":
                set_par_text(par, nama)
                changed.append(f"T2[{ci}] nama dosen")
            elif txt.startswith("NIDN/NUPTK"):
                set_par_text(par, id_line)
                changed.append(f"T2[{ci}] id dosen")

    # minta Word hitung ulang nomor halaman TOC saat dibuka
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        settings.append(uf)

    dst_parent = DST.parent
    if not dst_parent.exists():
        raise SystemExit(f"folder tidak ada: {dst_parent}")
    doc.save(str(DST))

    chk = Document(str(DST))
    sisa = [p.text.strip() for p in chk.paragraphs
            if any(k in p.text for k in ("(Nama", "....(", "NIDN/NUPTK"))]
    for c in chk.tables:
        for r in c.rows:
            for cell in r.cells:
                if any(k in cell.text for k in ("(Nama", "....(", "NIDN/NUPTK")):
                    sisa.append(cell.text.strip()[:80])
    print("berkas :", DST, DST.stat().st_size, "byte")
    print("diubah :", len(changed))
    for c in changed:
        print("  -", c)
    print("placeholder tersisa:", len(sisa))
    for s in sisa[:10]:
        print("  !", s)


if __name__ == "__main__":
    main()
