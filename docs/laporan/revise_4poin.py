# -*- coding: utf-8 -*-
"""Empat perubahan hasil bahasan dengan Rifan (14-15 Des 2026), ditulis ke docx.

1. Bab III 3.3: metode "iterative incremental" -> Prototype (siklus 5 tahap) + Gambar 3.3 baru.
2. Istilah "black-box" + "System Usability Scale (SUS)" eksplisit di 4.4.4 dan Tabel 4.1.
3. Istilah "kiosk" -> "antarmuka web" / "layar inspeksi" konsisten di seluruh dokumen.
4. Satu kalimat "model sebagai masukan" di 3.1.

Pustaka baru (field terverifikasi, bukan tebakan):
  Pressman & Maxim (2014)  OpenLibrary ISBN 9780078022128 -> McGraw-Hill Education, 2014, 976 hlm
  Brooke (1996)            Crossref 10.1201/9781498710411-35 (hlm 207-212) + editor dari
                           Crossref 10.1201/9781498710411 (Jordan, Thomas, McClelland, Weerdmeester)
  Lewis (2018)             Crossref 10.1080/10447318.2018.1455307, IJHCI 34(7) 577-590

Jalankan: .venv/Scripts/python.exe docs/laporan/revise_4poin.py
"""
import copy
import re
from pathlib import Path

import docx
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team")
DOCX = ROOT / "proposals" / "guide_captsone" / "PROPOSAL_CAPSTONE_Sukma_20261214.docx"
FIG = ROOT / "docs" / "laporan" / "figures" / "gambar_3_3_metode_pengembangan.png"
FONT = "Times New Roman"

# ---------------------------------------------------------------- teks baru
P182 = (
    "Metode pengembangan yang dipakai adalah Prototype. Siklusnya berulang dan berjalan "
    "searah jarum jam: komunikasi dengan pengguna untuk menetapkan kebutuhan, perancangan "
    "cepat (quick design), pembentukan prototipe yang dapat dijalankan, evaluasi oleh "
    "pengguna, lalu perbaikan prototipe sebelum siklus berikutnya dimulai (Pressman & Maxim, "
    "2014). Metode ini dipilih karena ketergantungan antar-komponen tinggi (data, model, "
    "aturan, antarmuka) sehingga menunggu seluruh komponen selesai sebelum menguji berisiko "
    "besar. Siklus yang direncanakan sebanyak empat iterasi, yaitu: iterasi 1 kontrak data dan "
    "taksonomi; iterasi 2 model dan layanan inferensi; iterasi 3 mesin aturan dan RAG; iterasi "
    "4 antarmuka web dan pengujian integrasi. Tahapan metode ditunjukkan pada Gambar 3.3."
)

P183 = (
    "Setiap iterasi menetapkan kriteria selesai yang dapat diperiksa, misalnya pada iterasi 1 "
    "kelima kelas cacat dan satu kelas OK harus konsisten di seluruh berkas kontrak data; pada "
    "iterasi 3 setiap verdict harus dapat ditelusuri ke daftar aturan yang memicunya. Hasil "
    "evaluasi pengguna pada tiap siklus menjadi masukan perbaikan siklus berikutnya, sehingga "
    "prototipe yang dinilai bukan prototipe pertama. Praktik ini mencegah pekerjaan dianggap "
    "selesai hanya karena kode sudah ditulis."
)

P256 = (
    "Pengujian direncanakan pada tiga tingkatan. Pertama, pengujian unit pada modul yang memuat "
    "logika keputusan, yaitu mesin aturan dan pencarian hibrida, menggunakan uji otomatis "
    "berbasis asersi. Kedua, pengujian fungsional dengan metode black-box pada layanan inferensi "
    "dan antarmuka: penguji hanya memberi masukan berupa skenario citra cacat dan citra baik, "
    "lalu memeriksa keluarannya tanpa menelaah struktur kode, yaitu kebenaran verdict, "
    "kelengkapan panel keterangan, dan konsistensi angka agregat. Ketiga, pengujian model untuk "
    "mengukur akurasi, presisi, recall, dan F1 pada subset uji setelah checkpoint diverifikasi. "
    "Aspek kegunaan antarmuka diukur dengan System Usability Scale (SUS) sepuluh butir (Brooke, "
    "1996; Lewis, 2018) yang diisi operator setelah mencoba prototipe. Ringkasan aspek uji dan "
    "indikator keberhasilannya disajikan pada Tabel 4.1."
)

P258_OLD = "Untuk lapisan antarmuka ditambahkan dua ukuran non-model, yaitu waktu pengambilan keputusan per unit dan tingkat keberhasilan operator menyelesaikan tugas tanpa bantuan."
P258_NEW = ("Untuk lapisan antarmuka ditambahkan tiga ukuran non-model, yaitu waktu pengambilan "
            "keputusan per unit, tingkat keberhasilan operator menyelesaikan tugas tanpa bantuan, "
            "dan skor System Usability Scale (SUS) pada rentang 0-100 yang dihitung dari sepuluh "
            "butir kuesioner (Brooke, 1996).")

P169_TAIL = "Bagan alur tahapan ditunjukkan pada Gambar 3.1."
P169_NEW_TAIL = ("Model klasifikasi dipakai sebagai masukan bagi lapisan keputusan dan antarmuka; "
                 "penelitian ini tidak mengevaluasi kontribusi arsitektur model, melainkan bagaimana "
                 "keluarannya diterjemahkan menjadi keputusan mutu yang dapat dibaca operator. "
                 "Bagan alur tahapan ditunjukkan pada Gambar 3.1.")

# ------------------------------------------------- terminologi: kiosk -> web
KIOSK_RULES = [
    ("antarmuka kiosk inspeksi visual otomatis", "antarmuka web inspeksi visual otomatis"),
    ("antarmuka kiosk inspeksi", "antarmuka web inspeksi"),
    ("antarmuka kiosk", "antarmuka web"),
    ("kiosk inspeksi visual otomatis", "antarmuka web inspeksi visual otomatis"),
    ("visual inspection kiosk interface", "visual inspection web interface"),
    ("kiosk interface", "web interface"),
    ("Antarmuka Kiosk Operator", "Antarmuka Web Operator"),
    ("kamera kiosk", "kamera area inspeksi"),
    ("layar kiosk berukuran besar", "layar inspeksi berukuran besar"),
    ("layar kiosk", "layar inspeksi"),
    ("Kiosk menampilkan", "Antarmuka web menampilkan"),
    ("berinteraksi dengan kiosk", "berinteraksi dengan antarmuka web"),
    ("dari kiosk untuk", "dari antarmuka web untuk"),
    ("kiosk web", "antarmuka web"),
    ("Target produk adalah kiosk inspeksi", "Target produk adalah antarmuka web inspeksi"),
    ("posisi kiosk", "posisi layar"),
]

CAP_OLD = "Gambar 3.3 Tahapan Metode Pengembangan"
CAP_NEW = "Gambar 3.3 Siklus Metode Prototype"

# ------------------------------------------------------- pustaka baru (APA 7)
NEW_REFS = [
    # (kunci urut abjad, segs (teks, italic?))
    ("Bovo,", [
        ("Brooke, J. (1996). SUS: A \u201cquick and dirty\u201d usability scale. In P. W. Jordan, "
         "B. Thomas, I. L. McClelland, & B. Weerdmeester (Eds.), ", 0),
        ("Usability evaluation in industry", 1),
        (" (pp. 207\u2013212). CRC Press. https://doi.org/10.1201/9781498710411-35", 0),
    ]),
    ("Lewis, P.,", [
        ("Lewis, J. R. (2018). The System Usability Scale: Past, present, and future. ", 0),
        ("International Journal of Human\u2013Computer Interaction, 34", 1),
        ("(7), 577\u2013590. https://doi.org/10.1080/10447318.2018.1455307", 0),
    ]),
    ("Redmon,", [
        ("Pressman, R. S., & Maxim, B. R. (2014). ", 0),
        ("Software engineering: A practitioner\u2019s approach", 1),
        (". McGraw-Hill Education.", 0),
    ]),
]


def norm(t):
    return " ".join(t.split())


def set_text(p, text):
    """Ganti seluruh isi paragraf dengan satu run, mempertahankan format run pertama."""
    runs = p.runs
    if not runs:
        p.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def _sub(text):
    new = text
    for a, b in KIOSK_RULES:
        new = new.replace(a, b)
    new = re.sub(r"\bkiosk\b", "antarmuka web", new)
    new = re.sub(r"\bKiosk\b", "Antarmuka web", new)
    return new


def apply_kiosk_rules(doc):
    """Ganti istilah per run (bukan per paragraf) supaya field nomor halaman TOC utuh."""
    changed = 0

    def para_hit(p):
        t = p.text
        if "kiosk" not in t.lower():
            return False
        for r in p.runs:
            new = _sub(r.text)
            if new != r.text:
                r.text = new
        if "kiosk" in p.text.lower():  # terpecah antar-run: fallback tulis ulang
            set_text(p, _sub(p.text))
        return True

    for p in doc.paragraphs:
        if para_hit(p):
            changed += 1
    for tb in doc.tables:
        for row in tb.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    if para_hit(p):
                        changed += 1
    return changed


def replace_figure(doc):
    """Ganti blob Gambar 3.3 + sesuaikan rasio.""" 
    if not FIG.exists():
        raise SystemExit("gambar 3.3 baru belum dibuat")
    blob = FIG.read_bytes()
    hit = 0
    for i_shp, shape in enumerate(doc.inline_shapes):
        name = shape._inline.graphic.graphicData.pic.nvPicPr.cNvPr.get("name") or ""
        if name != "gambar_3_2_metode_pengembangan.png" and i_shp != 3:
            continue
        rid = shape._inline.graphic.graphicData.pic.blipFill.blip.embed
        part = doc.part.rels[rid].target_part
        part._blob = blob
        # rasio baru 1500x700 = 2,14 (gambar lama 15,5 x 4,25 cm). Set lebar+tinggi
        # agar tidak gepeng; lebar 15,0 cm -> tinggi 7,0 cm.
        shape.width = Cm(15.0)
        shape.height = Cm(7.0)
        hit += 1
    if not hit:
        raise SystemExit("inline shape gambar_3_3 tidak ditemukan")
    return hit


def insert_refs(doc):
    paras = doc.paragraphs
    idx_p = max(i for i, p in enumerate(paras) if norm(p.text).upper() == "DAFTAR PUSTAKA")
    idx_l = next(i for i, p in enumerate(paras)
                 if norm(p.text).upper() == "LAMPIRAN" and i > idx_p)
    entries = [p for p in paras[idx_p + 1: idx_l] if norm(p.text)]
    if any(e.text.startswith("Brooke, J.") for e in entries):
        print("  pustaka baru sudah ada, dilewati")
        return 0
    model = copy.deepcopy(entries[0]._p)
    added = 0
    for key, segs in NEW_REFS:
        target = next((e for e in entries if norm(e.text).startswith(key)), None)
        anchor = target._p if target is not None else entries[-1]._p
        el = copy.deepcopy(model)
        for r in el.findall(qn("w:r")):
            el.remove(r)
        anchor.addnext(el)
        p = Paragraph(el, doc)
        for text, it in segs:
            run = p.add_run(text)
            run.font.name = FONT
            run.font.size = Pt(12)
            if it:
                run.italic = True
        p.alignment = entries[0].alignment
        p.paragraph_format.space_after = entries[0].paragraph_format.space_after
        p.paragraph_format.left_indent = Cm(1.27)
        p.paragraph_format.first_line_indent = Cm(-1.27)
        added += 1
    # urut abjad diperiksa ulang di verifikasi
    return added


def main():
    doc = docx.Document(str(DOCX))
    log = []

    # 1. Prototype
    set_text(doc.paragraphs[182], P182)
    set_text(doc.paragraphs[183], P183)
    n_fig = replace_figure(doc)
    log.append(f"1. par 182/183 -> Prototype; gambar 3.3 diganti ({n_fig})")

    # caption + daftar gambar: ganti di tingkat run agar nomor halaman (tab) tidak hilang
    cap = 0
    for p in doc.paragraphs:
        if CAP_OLD not in p.text:
            continue
        for r in p.runs:
            if CAP_OLD in r.text:
                r.text = r.text.replace(CAP_OLD, CAP_NEW)
                cap += 1
    log.append(f"   caption 'Gambar 3.3' diperbarui ({cap} run)")

    # 2. black-box + SUS
    set_text(doc.paragraphs[256], P256)
    t = doc.tables[6]
    cells = {
        (4, 2): ("Uji fungsional black-box dengan skenario citra cacat dan citra baik "
                 "(masukan-keluaran diperiksa tanpa menelaah kode)"),
        (6, 2): "Uji kegunaan terbatas pada jarak berdiri dengan kuesioner SUS 10 butir",
        (6, 3): ("Skor SUS 0-100 dan keberhasilan operator menyelesaikan tugas tanpa bantuan; "
                 "waktu keputusan per unit tercatat"),
    }
    for (r, c), txt in cells.items():
        p = t.rows[r].cells[c].paragraphs[0]
        set_text(p, txt)
    p258 = next(p for p in doc.paragraphs if P258_OLD in p.text)
    set_text(p258, p258.text.replace(P258_OLD, P258_NEW))
    log.append("2. black-box + SUS: par 256, Tabel 4.1 baris 4 & 6, par 258")

    # 3. kiosk -> web
    n = apply_kiosk_rules(doc)
    log.append(f"3. terminologi kiosk -> web: {n} paragraf/sel")

    # 4. kalimat model sebagai masukan
    p169 = next(p for p in doc.paragraphs if p.text.strip().endswith(P169_TAIL)
                and p.text.startswith("Pengembangan dilakukan"))
    set_text(p169, p169.text.replace(P169_TAIL, P169_NEW_TAIL))
    log.append("4. kalimat 'model sebagai masukan' di 3.1")

    # pustaka
    na = insert_refs(doc)
    log.append(f"+ pustaka: {na} entri (Brooke 1996, Lewis 2018, Pressman & Maxim 2014)")

    doc.save(str(DOCX))
    print("\n".join(log))
    print("saved:", DOCX)


if __name__ == "__main__":
    main()
