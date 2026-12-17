# -*- coding: utf-8 -*-
"""Revisi laporan capstone sesuai arahan Bu Dhany (14 Des 2026).

Masuk : proposals/guide_captsone/LAPORAN_CAPSTONE_TEMPLATE2026-FULL_Sukma_20261213.docx
Keluar: proposals/guide_captsone/PROPOSAL_CAPSTONE_Sukma_20261214.docx

Paket A (mandiri, tanpa data Wafiq/Rifan):
  A1 hapus klaim hasil (3.7, 4.5, 5.1, abstrak)
  A2 Bab V -> KESIMPULAN SEMENTARA 1-3, tanpa saran
  A3 hapus 4.5 Implementasi
  A4 isi slot kosong: 1.5.2, 1.6, 4.2.1, 4.2.3, 4.3.1, 4.3.2, 4.4.4, Lampiran 2
  A5 Gantt + rencana pengujian + metrik di 4.4.4
  A6 wireframe kiosk + dashboard di 4.4.3
  A7 buang sub-bab liar (1.7, 1.8, 2.3, 3.4-3.7, 4.5.4)
  A8 daftar isi/tabel/gambar/lampiran dibangun ulang + sampul "PROPOSAL PENELITIAN"
Sisa placeholder: 1.5.1 & 1.5.3 (data kantor Wafiq).
"""
import copy
import sys
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team")
SRC = ROOT / "proposals" / "guide_captsone" / "LAPORAN_CAPSTONE_TEMPLATE2026-FULL_Sukma_20261213.docx"
OUT = ROOT / "proposals" / "guide_captsone" / "PROPOSAL_CAPSTONE_Sukma_20261214.docx"
FIG = ROOT / "docs" / "laporan" / "figures"

sys.path.insert(0, str(ROOT / "docs" / "laporan"))
import build_lists  # noqa: E402

doc = docx.Document(str(SRC))
body = doc.element.body
FONT = "Times New Roman"
LIST_STYLE = build_lists.LIST_STYLE
SKIP_STYLE = ("toc 1", "toc 2", "toc 3", LIST_STYLE, "TOC Heading")


def norm(t):
    return " ".join(t.split())


def P(el):
    return Paragraph(el, doc)


def find(prefix, style=None, heading=False):
    """Cari paragraf body (entri daftar dilewati)."""
    for p in doc.paragraphs:
        if p.style.name in SKIP_STYLE:
            continue
        if style is not None:
            if p.style.name != style:
                continue
        elif heading and not p.style.name.startswith("Heading"):
            continue
        if norm(p.text).startswith(prefix):
            return p
    raise KeyError(prefix)


def is_heading(el):
    return el.tag == qn("w:p") and P(el).style.name.startswith("Heading")


def block(h):
    out, cur = [], h._p.getnext()
    while cur is not None and cur.tag != qn("w:sectPr") and not is_heading(cur):
        out.append(cur)
        cur = cur.getnext()
    return out


def kill(h, keep=()):
    for e in block(h):
        if e not in keep:
            body.remove(e)
    body.remove(h._p)


def set_text(p, text):
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r._r.getparent().remove(r._r)
    else:
        p.add_run(text)


def clone(text, model):
    el = copy.deepcopy(model._p)
    rs = el.findall(qn("w:r"))
    for r in rs[1:]:
        el.remove(r)
    if not rs:
        return el
    r0 = rs[0]
    for ch in list(r0):
        if ch.tag != qn("w:rPr"):
            r0.remove(ch)
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = text
    r0.append(t)
    return el


def after_el(anchor_el, texts, model=None):
    model = model or MODEL_BODY
    ref, out = anchor_el, []
    for t in texts:
        el = clone(t, model)
        ref.addnext(el)
        ref = el
        out.append(P(el))
    return out


def after(p_or_el, texts, model=None):
    el = p_or_el._p if hasattr(p_or_el, "_p") else p_or_el
    return after_el(el, texts, model)


def add_para_after(p, text, size=11, bold=False, italic=False, align=None,
                   space_after=6, style="Normal"):
    """Pengganti build_laporan.add_para_after (dipakai build_lists)."""
    np_ = P(clone("", p))
    p._p.addnext(np_._p)
    pPr = np_._p.find(qn("w:pPr"))
    if pPr is not None:
        for tag in ("w:numPr", "w:outlineLvl"):
            for el in pPr.findall(qn(tag)):
                pPr.remove(el)
    np_.style = doc.styles[style]
    if align is not None:
        np_.alignment = align
    np_.paragraph_format.space_after = Pt(space_after)
    if text:
        r = np_.add_run(text)
        r.font.name = FONT
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
    return np_


MODEL_BODY = find("Industri manufaktur plastik")
MODEL_NUM = find("1. Bagaimana merancang antarmuka kiosk")
MODEL_CAP = find("Tabel 2.1 Ringkasan Penelitian", style="Caption")
USABLE_CM = min(
    (s.page_width - s.left_margin - s.right_margin) / 360000 for s in doc.sections) - 0.2


def figure(anchor, img, caption, width=None):
    pic = after(anchor, [""])[0]
    pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic.paragraph_format.first_line_indent = None
    pic.add_run().add_picture(str(img), width=Cm(width or USABLE_CM))
    return after(pic, [caption], model=MODEL_CAP)[0]


def table(anchor, rows):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = doc.styles["Table Grid"]
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = t.cell(ri, ci)
            cell.text = val
            for pp in cell.paragraphs:
                pp.paragraph_format.space_after = Pt(2)
                for r in pp.runs:
                    r.font.size = Pt(9)
                    r.font.name = FONT
                    r.font.bold = ri == 0
    (anchor._p if hasattr(anchor, "_p") else anchor).addnext(t._tbl)
    return t


# =====================================================================
# A7 — buang sub-bab liar (isi diselamatkan)
# =====================================================================
h = find("2.3 Kerangka Pemikiran", heading=True)
keep = []
for e in block(h):
    if e.tag == qn("w:tbl"):
        keep.append(e)
    elif e.tag == qn("w:p"):
        t = norm(P(e).text)
        if (t.startswith("Kerangka pemikiran menghubungkan")
                or t.startswith("Gambar 2.1")
                or e.findall(".//" + qn("w:drawing"))):
            keep.append(e)
kill(h, keep=keep)
anchor = find("Gambar 2.1 Kerangka Pemikiran", style="Caption")
for e in keep:
    anchor._p.addnext(e)
    anchor = P(e)

h = find("3.4 Data dan Sumber Data", heading=True)
keep = [e for e in block(h)
        if not (e.tag == qn("w:p") and norm(P(e).text).startswith("Tidak ada slot"))]
kill(h, keep=keep)
anchor = find("Perangkat keras pengembangan adalah satu komputer")
for e in keep:
    anchor._p.addnext(e)
    anchor = P(e)
set_text(find("Gambar 3.3 Penggunaan Data", style="Caption"), "Gambar 3.2 Penggunaan Data")
set_text(find("Gambar 3.2 Tahapan Metode Pengembangan", style="Caption"),
         "Gambar 3.3 Tahapan Metode Pengembangan")

kill(find("3.5 Metode Pengujian", heading=True))

h = find("3.6 Metrik Evaluasi", heading=True)
tbl_metrik = [e for e in block(h) if e.tag == qn("w:tbl")]
kill(h)

kill(find("3.7 Hasil Awal", heading=True))
kill(find("1.8 Target Luaran", heading=True))
kill(find("1.7 Ruang Lingkup", heading=True))
while True:
    h45 = next((p for p in doc.paragraphs
                if p.style.name.startswith("Heading") and norm(p.text).startswith("4.5")), None)
    if h45 is None:
        break
    kill(h45)

set_text(find("4.4.4 Rencana Implementasi", heading=True),
         "4.4.4 Rencana Implementasi dan Pengujian")

# =====================================================================
# A1 — abstrak tanpa klaim hasil
# =====================================================================
set_text(find("Inspeksi mutu produk injection molding di lantai produksi masih bergantung"),
         "Inspeksi mutu produk injection molding di lantai produksi masih bergantung pada "
         "pengamatan mata operator. Cara ini lambat pada volume tinggi, melelahkan, dan "
         "menghasilkan keputusan yang berbeda antaroperator karena pencahayaan serta standar "
         "pengamatan tidak seragam. Penelitian ini merancang antarmuka kiosk inspeksi visual "
         "otomatis yang menerjemahkan keluaran model klasifikasi menjadi keputusan mutu yang dapat "
         "dibaca operator tanpa latar belakang teknis, dilengkapi dashboard rekapitulasi untuk "
         "supervisor. Data yang dipakai adalah 2.234 citra produksi nyata dari dua part, terdiri "
         "atas 989 citra cacat dan 1.245 citra baik, yang diolah menjadi kontrak data dengan lima "
         "kelas cacat, yaitu short shot 266, silver streak 260, minus collar 235, flash 161, dan "
         "filter media over 67 citra, ditambah satu kelas OK. Metode pengembangan memakai siklus "
         "prototipe: audit integritas data, penyeragaman taksonomi, rancangan layanan inferensi "
         "berbasis ekstraktor fitur DINOv2, mesin aturan yang mengubah keluaran model menjadi skor "
         "dan verdict, serta pencarian hibrida atas basis pengetahuan untuk menyajikan penyebab "
         "dan tindakan perbaikan. Pengujian direncanakan pada tiga tingkatan, yaitu uji unit mesin "
         "aturan dan pencarian hibrida, uji fungsional antarmuka, serta evaluasi metrik model "
         "setelah checkpoint diverifikasi. Keterbatasan yang dinyatakan terbuka adalah label "
         "bersifat image-level, sebaran kelas timpang antar-part, dan kelas filter media over hanya "
         "67 citra.")

set_text(find("Quality inspection of injection molding products on the production floor"),
         "Quality inspection of injection molding products on the production floor still relies on "
         "human visual assessment. This approach is slow at high volume, prone to fatigue, and "
         "produces inconsistent decisions between operators because lighting and observation "
         "standards are not uniform. This study designs an automated visual inspection kiosk "
         "interface that translates classification model output into quality decisions readable by "
         "operators without a technical background, complemented by a summary dashboard for "
         "supervisors. The dataset consists of 2,234 real production images from two parts, "
         "comprising 989 defective and 1,245 good images, processed into a data contract with five "
         "defect classes, namely short shot 266, silver streak 260, minus collar 235, flash 161, "
         "and filter media over 67 images, plus one OK class. The development method follows a "
         "prototyping cycle: data integrity audit, taxonomy unification, an inference service "
         "design based on the DINOv2 feature extractor, a rule engine that converts model output "
         "into scores and verdicts, and hybrid retrieval over a knowledge base to present causes "
         "and corrective actions. Evaluation is planned at three levels: unit tests of the rule "
         "engine and hybrid retrieval, functional tests of the interface, and model metric "
         "evaluation after the checkpoint is verified. Stated limitations are that labels are "
         "image-level, class distribution is uneven across parts, and the filter media over class "
         "has only 67 images.")

# =====================================================================
# A2 — Bab V jadi KESIMPULAN SEMENTARA
# =====================================================================
h5 = find("BAB V", heading=True)
set_text(h5, "BAB V ")
h5.runs[0].add_break()
h5.add_run("KESIMPULAN SEMENTARA")

for p in list(doc.paragraphs):
    if p.style.name.startswith("Heading") and norm(p.text).startswith("5.1 Kesimpulan"):
        body.remove(p._p)
        break

intro = find("Pengembangan berhasil menghasilkan antarmuka kiosk")
set_text(intro,
         "Berdasarkan latar belakang permasalahan dan landasan teori yang telah diuraikan, dapat "
         "dirumuskan beberapa kesimpulan sementara dalam rencana penelitian ini sebagai berikut:")
after(intro, [
    "1. Inspeksi mutu pada proses injection molding saat ini masih dilakukan secara visual oleh "
    "operator. Cara tersebut lambat pada volume tinggi, subjektif, tidak terekam, dan "
    "rekapitulasinya disusun manual, sehingga keputusan antar-shift sulit dibandingkan dan diaudit.",
    "2. Penelitian ini merancang antarmuka kiosk inspeksi, mesin aturan keputusan, dan dashboard "
    "rekapitulasi yang diharapkan membuat keputusan mutu konsisten, tertelusur ke aturan "
    "pemicunya, dan dapat direkapitulasi otomatis dengan angka yang selalu sama dengan data sumber.",
    "3. Penelitian ini direncanakan dilanjutkan menjadi Tugas Akhir dengan aplikasi berbasis web "
    "menggunakan PHP, JavaScript, SQLite, HTML, dan CSS, disertai perbaikan checkpoint model "
    "klasifikasi agar metrik akurasi, presisi, recall, dan F1 dapat dilaporkan, serta uji lapangan "
    "terbatas di lantai produksi.",
], model=MODEL_NUM)
kill(find("5.2 Saran", heading=True))

# =====================================================================
# A4 — slot kosong yang datanya sudah ada
# =====================================================================
set_text(find("[BELUM ADA — isi: dampak lingkungan"),
         "Secara sustainibilitas, keputusan mutu yang konsisten berpotensi menekan jumlah produk "
         "baik yang keliru ditolak (false reject) sehingga material dan energi yang sudah dipakai "
         "pada proses injeksi tidak terbuang percuma. Pencatatan keputusan yang tertelusur juga "
         "memudahkan penelusuran akar masalah cacat, sehingga perbaikan proses diarahkan pada "
         "penyebabnya, bukan pada penambahan pemeriksaan manual. Sistem dirancang berjalan pada "
         "satu unit komputer tanpa GPU khusus agar kebutuhan daya dan pengadaan perangkat tetap "
         "rendah. Penilaian kuantitatif terhadap penghematan material dan penurunan tingkat "
         "penolakan belum dilakukan pada tahap proposal ini dan direncanakan pada pengujian "
         "lapangan.")

# 1.5.1 — analisis kualitatif mandiri; angka siklus & reject rate menyusul dari bagian produksi.
set_text(find("[BELUM ADA — isi: proses injection molding"),
         "Proses pembuatan kedua part berjalan pada satu lini injection molding. Bahan bijih plastik "
         "dilelehkan, diinjeksikan ke rongga cetakan, didinginkan, lalu part dikeluarkan dan dipangkas "
         "sisa geratisnya. Pada proses seperti ini keputusan mutu diambil setelah part dingin, sehingga "
         "temuan cacat baru diketahui ketika nilai tambah material dan waktu mesin sudah terpakai "
         "penuh. Kondisi tersebut membuat dua hal penting bagi rancangan sistem. Pertama, keputusan "
         "harus cepat agar part tidak menumpuk di area inspeksi dan menghambat siklus mesin berikutnya. "
         "Kedua, keputusan harus konsisten antar-shift, karena satu keputusan yang keliru pada arah mana "
         "pun menimbulkan biaya, yaitu produk cacat yang lolos ke perakitan atau produk baik yang "
         "ditolak percuma. Dari sisi kemampuan produksi, sistem ini tidak mengubah parameter mesin, "
         "siklus, maupun cetakan, sehingga tidak menambah risiko terhadap proses yang sedang berjalan. "
         "Rancangan hanya menambah satu titik pengambilan citra dan satu layar keputusan di ujung lini. "
         "Angka waktu siklus, tingkat penolakan, dan kapasitas produksi per shift belum diperoleh dari "
         "bagian produksi, sehingga perkiraan dampak kuantitatif dicatat sebagai keterbatasan proposal "
         "ini dan akan diukur pada pengujian lapangan.")

set_text(find("[BELUM ADA — isi: karakteristik part plastik"),
         "Produk yang diperiksa adalah dua part plastik hasil injeksi dari satu lini produksi, yaitu "
         "GRILLE ROOM VENT ASSY dan UPPR-CVR LWR-CVR, yang berfungsi sebagai penutup dan penyangga "
         "ventilasi pada unit pendingin ruangan. Keduanya merupakan part fungsional berdinding tipis "
         "dengan rusuk penguat, sehingga pengisian rongga cetakan harus merata agar tidak timbul "
         "kekurangan material maupun garis aliran. Cacat yang diperiksa berjumlah lima kelas, yaitu "
         "short shot dan minus collar yang bersifat dimensional dan berkategori kritis, flash dan "
         "filter media over yang berkategori mayor, serta silver streak yang bersifat permukaan dan "
         "berkategori minor.")
after(find("Produk yang diperiksa adalah dua part plastik hasil injeksi"), [
    "Acuan penerimaan produk memakai ISO 20457:2026 tentang toleransi dan kondisi penerimaan produk "
    "plastik cetak, sedangkan tata kelola rekaman mutunya mengikuti kerangka ISO 9001:2026. Kedua "
    "standar tersebut dipakai sebagai acuan istilah dan prosedur, bukan sebagai sumber nilai ambang "
    "numerik. Nilai ambang keputusan pada sistem diturunkan dari bobot tingkat keparahan tiap kelas "
    "cacat yang disepakati bersama tim, yaitu kritis, mayor, dan minor, sehingga produk dengan cacat "
    "kritis tidak dapat lolos sebagai produk baik. Toleransi dimensi per part beserta batas "
    "penyimpangan yang diizinkan belum diperoleh dari bagian produksi, sehingga penetapannya dicatat "
    "sebagai keterbatasan penelitian ini."])

p16 = find("[BELUM ADA — isi: alur operator memakai kiosk")
set_text(p16,
         "Produk direncanakan dipakai pada alur inspeksi berikut. (1) Operator menempatkan produk "
         "hasil injeksi di area pengambilan citra dan mengambil gambar melalui kamera kiosk. "
         "(2) Sistem menjalankan klasifikasi dan meneruskan hasilnya ke mesin aturan. (3) Kiosk "
         "menampilkan verdict ACCEPT, REVIEW, atau REJECT beserta skor 0-100 dan kelas cacatnya. "
         "(4) Bila verdict bukan ACCEPT, operator membuka panel keterangan untuk melihat kategori, "
         "tingkat keparahan, luas area, keyakinan model, serta rekomendasi penyebab dan tindakan "
         "perbaikan dari basis pengetahuan. (5) Operator menindaklanjuti sesuai kategori (diterima, "
         "diperiksa ulang, atau ditolak) dan hasilnya tercatat untuk rekapitulasi supervisor. Alur "
         "ini menempatkan sistem sebagai pendukung keputusan, sedangkan keputusan akhir tetap di "
         "tangan operator.")
after(p16, [
    "Luaran yang ditargetkan dari Capstone ini terdiri atas tiga komponen, yaitu rancangan produk "
    "berupa antarmuka kiosk inspeksi beserta mesin aturan dan dashboard rekapitulasi; laporan "
    "Capstone sebagaimana dokumen ini; dan artikel ilmiah awal yang merangkum metode serta rencana "
    "pengujian."])

p421 = find("[BELUM ADA — isi: daftar fungsi utama aplikasi")
set_text(p421, "Fungsi utama produk dirinci sebagai berikut:")
after(p421, [
    "1. Menerima citra produk dari kamera kiosk atau berkas, lalu menjalankannya ke layanan "
    "inferensi.",
    "2. Menampilkan verdict ACCEPT, REVIEW, atau REJECT beserta skor 0-100.",
    "3. Menampilkan kelas cacat, kategori, tingkat keparahan, luas area, dan keyakinan model.",
    "4. Menyajikan rekomendasi penyebab dan tindakan perbaikan dari basis pengetahuan.",
    "5. Menampilkan panel keterangan yang merinci hasil klasifikasi satu produk.",
    "6. Menampilkan rekapitulasi total, OK, NG, dan waktu cacat terakhir pada layar kiosk.",
    "7. Mencatat waktu dan hasil setiap keputusan untuk keperluan audit antar-shift.",
    "8. Menyajikan dashboard supervisor berisi sebaran per kelas cacat dan rekapitulasi verdict.",
], model=MODEL_NUM)

p423 = find("[BELUM ADA — isi: batasan teknis dan operasional")
set_text(p423, "Batasan produk yang dikembangkan adalah sebagai berikut:")
after(p423, [
    "1. Lingkup klasifikasi bersifat image-level, yaitu satu label untuk satu citra produk, bukan "
    "lokalisasi piksel atau kotak pembatas; karena itu metrik berbasis kotak (mAP, IoU) tidak "
    "dipakai.",
    "2. Data penelitian berjumlah 2.234 citra dari dua part, yaitu GRILLE ROOM VENT ASSY dan "
    "UPPR-CVR LWR-CVR, dengan 989 citra NG dan 1.245 citra OK.",
    "3. Sebaran kelas timpang antar-part: silver streak hanya berasal dari GRILLE, sedangkan flash, "
    "filter media over, dan minus collar hanya berasal dari UPPR-CVR.",
    "4. Kelas tersepi adalah filter media over dengan 67 citra, sehingga recall kelas ini "
    "dilaporkan terpisah.",
    "5. Folder NG - SILVER pada part UPPR-CVR LWR-CVR kosong (0 berkas) dan diabaikan.",
    "6. Pengembangan berfokus pada lapisan pengolahan data, mesin aturan keputusan, dan antarmuka, "
    "dengan model computer vision serta basis pengetahuan disediakan oleh anggota tim.",
    "7. Verdict bersifat pendukung keputusan; keputusan akhir tetap berada pada operator "
    "(human-in-the-loop).",
    "8. Lingkungan operasi dibatasi pada satu unit komputer tanpa GPU khusus beserta kamera dan "
    "layar kiosk, tanpa server terpisah maupun layanan awan.",
], model=MODEL_NUM)

set_text(find("[BELUM ADA — isi: spesifikasi mesin injection molding"),
         "Kebutuhan perangkat keras pada rancangan ini adalah satu unit komputer tanpa GPU khusus "
         "sebagai pengolah citra dan penjalan layanan inferensi, satu kamera untuk pengambilan citra "
         "produk di area inspeksi, dan satu layar kiosk berukuran besar yang ditempatkan di lantai "
         "produksi agar verdict terbaca dari jarak berdiri. Perangkat keras mesin injection molding "
         "tidak diubah, karena sistem hanya memakai citra produk yang dihasilkan dari proses yang "
         "sudah berjalan. Tidak ada server terpisah maupun layanan awan pada rancangan ini.")

set_text(find("[BELUM ADA — isi: stack perangkat lunak"),
         "Kebutuhan perangkat lunak dibagi dua. Pada Tugas Akhir, aplikasi direncanakan dibangun "
         "sebagai aplikasi berbasis web menggunakan bahasa pemrograman PHP dan JavaScript, dengan "
         "basis data SQLite serta antarmuka HTML dan CSS. Pada purwarupa penelitian ini, layanan "
         "inferensi dan pencarian pengetahuan dijalankan dengan Python, PyTorch untuk ekstraktor "
         "fitur DINOv2, serta FastAPI sebagai penyedia layanan, dan seluruh kode dikelola dengan Git "
         "beserta berkas kebutuhan (requirements) agar dapat dipasang ulang.")

# =====================================================================
# A6 — 4.4.3 Disain Produk Diusulkan: wireframe kiosk + dashboard
# =====================================================================
last = after(find("Gambar 4.3 Desain dan Arsitektur Produk", style="Caption"), [
    "Rancangan antarmuka kiosk operator disusun untuk dibaca dalam hitungan detik pada jarak "
    "berdiri dan pencahayaan lantai produksi. Susunannya memuat area umpan citra berukuran besar, "
    "verdict dan skor pada blok tengah, panel keterangan di sisi kanan, serta footer agregat total, "
    "OK, dan NG. Panel keterangan memuat kelas cacat, kategori, tingkat keparahan, luas area, "
    "keyakinan model, tindakan, dan rekomendasi dari basis pengetahuan. Rancangan ini ditunjukkan "
    "pada Gambar 4.4."])[0]
cap = figure(last, FIG / "gambar_wireframe_kiosk.png",
             "Gambar 4.4 Rancangan Antarmuka Kiosk Operator (wireframe)")
last = after(cap, [
    "Dashboard supervisor dirancang terpisah dari layar kiosk karena kebutuhannya berbeda: operator "
    "membutuhkan verdict per unit, sedangkan supervisor membutuhkan agregat dan tren antar-shift. "
    "Dashboard memuat empat kartu indikator, yaitu total, OK, NG, dan persentase NG, disertai "
    "sebaran jumlah per kelas cacat dan rekapitulasi verdict. Rancangannya ditunjukkan pada "
    "Gambar 4.5. Angka pada gambar tersebut adalah contoh tata letak, bukan hasil pengukuran."])[0]
cap = figure(last, FIG / "gambar_4_6_dashboard_wireframe.png",
             "Gambar 4.5 Rancangan Dashboard Rekapitulasi Mutu (wireframe)")
after(cap, [
    "Pengolahan data menjadi prasyarat kedua rancangan tersebut, karena angka yang salah pada "
    "sumber akan terbawa ke seluruh tampilan. Prosedurnya lima tahap: audit integritas berkas, "
    "penyeragaman taksonomi pada berkas kontrak data, pemetaan jumlah per part, pembagian subset "
    "latih, validasi, dan uji, lalu rekapitulasi otomatis jumlah per kelas. Pemeriksaan silang "
    "dijalankan pada setiap tahap dengan aturan sederhana namun tegas, yaitu jumlah OK ditambah "
    "jumlah NG harus sama dengan total, dan jumlah seluruh kelas cacat harus sama dengan jumlah NG."])

# =====================================================================
# A5 — 4.4.4 Rencana Implementasi dan Pengujian
# =====================================================================
p444 = find("[BELUM ADA — isi: Gantt Chart")
set_text(p444,
         "Rencana implementasi disusun untuk rentang Desember 2026 sampai Juli 2027 dengan sembilan "
         "aktivitas yang sebagian berjalan paralel. Aktivitas yang menjadi prasyarat, yaitu audit "
         "data dan penyeragaman taksonomi, ditempatkan paling awal, sedangkan perbaikan dan "
         "verifikasi checkpoint model dijadwalkan pada dua bulan pertama agar evaluasi metrik dapat "
         "dilakukan setelahnya. Urutan rencana tersebut ditunjukkan pada Gambar 4.6.")
cap = figure(p444, FIG / "gambar_gantt_rencana.png",
             "Gambar 4.6 Gantt Chart Rencana Implementasi Capstone")
last = after(cap, [
    "Pengujian direncanakan pada tiga tingkatan. Pertama, pengujian unit pada modul yang memuat "
    "logika keputusan, yaitu mesin aturan dan pencarian hibrida, menggunakan uji otomatis berbasis "
    "asersi. Kedua, pengujian fungsional pada layanan inferensi dan antarmuka dengan skenario citra "
    "cacat dan citra baik untuk memeriksa kebenaran verdict, kelengkapan panel keterangan, dan "
    "konsistensi angka agregat. Ketiga, pengujian model untuk mengukur akurasi, presisi, recall, "
    "dan F1 pada subset uji setelah checkpoint diverifikasi. Ringkasan aspek uji dan indikator "
    "keberhasilannya disajikan pada Tabel 4.1."])[0]
cap = after(last, ["Tabel 4.1 Rencana Pengujian dan Indikator Keberhasilan"], model=MODEL_CAP)[0]
t = table(cap, [
    ["No", "Aspek Uji", "Metode", "Indikator Keberhasilan"],
    ["1", "Kontrak data", "Pemeriksaan silang berkas kontrak data, basis pengetahuan, dan antarmuka",
     "Lima kelas cacat dan satu kelas OK konsisten pada seluruh berkas"],
    ["2", "Mesin aturan", "Uji unit berbasis asersi atas daftar cacat buatan",
     "Setiap verdict dapat ditelusuri ke aturan pemicu; skor pada rentang 0-100"],
    ["3", "Pencarian hibrida", "Uji unit BM25, dense, dan RRF dengan kueri nama kelas",
     "Dokumen kelas cacat yang benar masuk tiga peringkat teratas"],
    ["4", "Layanan inferensi dan antarmuka", "Uji fungsional dengan citra cacat dan citra baik",
     "Verdict, panel keterangan, dan angka agregat tampil sesuai skenario"],
    ["5", "Konsistensi angka", "Pemeriksaan silang otomatis pada rekapitulasi",
     "Total sama dengan OK ditambah NG; jumlah seluruh kelas cacat sama dengan NG"],
    ["6", "Keterbacaan antarmuka", "Uji kegunaan terbatas pada jarak berdiri",
     "Operator menyelesaikan tugas tanpa bantuan; waktu keputusan per unit tercatat"],
    ["7", "Model klasifikasi", "Evaluasi pada subset uji setelah checkpoint diverifikasi",
     "Accuracy, precision, recall, dan F1 dilaporkan per kelas dan makro, termasuk bila rendah"],
])
last = after(t._tbl, [
    "Karena sistem melakukan klasifikasi tingkat gambar, metrik yang dipakai adalah akurasi, "
    "precision, recall, dan F1 untuk setiap kelas cacat maupun rata-rata makro. Metrik deteksi "
    "objek seperti mAP tidak dipakai karena sistem tidak menghasilkan kotak pembatas. Untuk lapisan "
    "antarmuka ditambahkan dua ukuran non-model, yaitu waktu pengambilan keputusan per unit dan "
    "tingkat keberhasilan operator menyelesaikan tugas tanpa bantuan. Definisi tiap metrik "
    "dirumuskan pada Tabel 4.2."])[0]
cap = after(last, ["Tabel 4.2 Definisi Metrik Evaluasi"], model=MODEL_CAP)[0]
ref = cap._p
for e in tbl_metrik:
    ref.addnext(e)
    ref = e

# =====================================================================
# Lampiran 2 -> Prosedur Pengolahan Data (metode document analysis)
# =====================================================================
set_text(find("Lampiran 2. Hasil Wawancara", heading=True),
         "Lampiran 2. Prosedur Pengolahan Data")
p = find("[BELUM ADA — template 2026 meminta lampiran hasil wawancara")
set_text(p, "Lampiran ini memuat prosedur pengolahan data primer berupa arsip citra produksi. "
            "Pengumpulan data dilakukan dengan analisis dokumen, tanpa wawancara maupun kuesioner.")
after(p, [
    "1. Inventarisasi berkas. Seluruh berkas citra dihitung per part dan per folder kelas, lalu "
    "dicatat nama berkas, ukuran, dan ekstensinya. Pemeriksaan ini menemukan berkas duplikat dan "
    "citra rusak yang tidak dapat dibaca.",
    "2. Penyeragaman taksonomi. Lima kelas cacat ditetapkan bersama tim beserta kode, kategori, "
    "tingkat keparahan, dan warna. Nama folder lapangan dipetakan ke kode kelas, misalnya folder "
    "NG - SILVER dipetakan ke silver_streak dan NG - FLASH ke flash. Hasil pemetaan ditulis pada "
    "satu berkas kontrak data yang menjadi rujukan tunggal bagi berkas model, basis pengetahuan, "
    "dan antarmuka.",
    "3. Pemetaan jumlah per part. Jumlah citra per kelas dihitung terpisah untuk GRILLE ROOM VENT "
    "ASSY dan UPPR-CVR LWR-CVR, karena taksonomi kedua part tidak simetris. Folder NG - SILVER "
    "pada part UPPR-CVR LWR-CVR berisi 0 berkas sehingga tidak menyumbang data.",
    "4. Pembagian subset. Citra dibagi menjadi 80% latih, 10% validasi, dan 10% uji dengan seed "
    "tetap agar hasil dapat direproduksi. Pembagian dilakukan pada tingkat gambar dan dijaga agar "
    "setiap kelas terwakili pada ketiga subset.",
    "5. Pemeriksaan silang. Pada setiap tahap dijalankan aturan yang sama, yaitu jumlah OK "
    "ditambah jumlah NG harus sama dengan total, dan jumlah seluruh kelas cacat harus sama dengan "
    "jumlah NG. Hasil akhir: 266 + 161 + 260 + 67 + 235 = 989 citra NG, dan 989 + 1.245 = 2.234 "
    "citra total.",
], model=MODEL_NUM)

# =====================================================================
# Rapikan rujukan silang & sisa kalimat berbunyi hasil
# =====================================================================
def sub(prefix, old, new):
    p = find(prefix)
    t = norm(p.text)
    assert old in t, (prefix, old)
    set_text(p, t.replace(old, new))


sub("Sebelum sistem ini dikembangkan", "Diagram 4.1", "Gambar 4.1")
sub("Metode pengembangan yang dipakai adalah iterative incremental",
    "Tahapan metode ditunjukkan pada Gambar 3.2.",
    "Tahapan metode ditunjukkan pada Gambar 3.3.")
sub("Teknik pengumpulan data yang dipakai adalah analisis dokumen",
    "Rincian komposisi per part dan per kelas disajikan pada Tabel 3.1.",
    "Rincian komposisi per part dan per kelas disajikan pada Tabel 3.1, sedangkan alur "
    "penggunaan data dari arsip citra hingga subset latih, validasi, dan uji ditunjukkan pada "
    "Gambar 3.2.")
sub("Produk berupa antarmuka web kiosk",
    "yang berjalan pada satu layar", "yang dirancang berjalan pada satu layar")
sub("Manfaat bagi operator adalah keputusan inspeksi",
    "yang diuji pada data produksi nyata",
    "yang direncanakan diuji pada data produksi nyata")
sub("Metode pengembangan yang dipakai adalah iterative incremental",
    "Siklus yang dijalankan sebanyak empat iterasi",
    "Siklus yang direncanakan sebanyak empat iterasi")

sub("Perbedaan sistem ini dengan studi di atas",
    "Ketiga, sistem diuji pada dataset produksi nyata dua part",
    "Ketiga, sistem direncanakan diuji pada dataset produksi nyata dua part")
sub("Metode pengembangan yang dipakai adalah iterative incremental",
    "setiap iterasi menghasilkan satu bagian sistem yang dapat dijalankan dan diuji",
    "setiap iterasi menargetkan satu bagian sistem yang dapat dijalankan dan diuji")
sub("Solusi yang dipilih adalah Alternatif 3",
    "hal ini dinyatakan sebagai batasan pada Bab I dan diuji dampaknya pada Bab IV.",
    "hal ini dinyatakan sebagai batasan pada Bab I dan dampaknya akan ditinjau pada Bab IV.")

sub("Pengembangan dilakukan dalam lima tahap berurutan",
    "Diagram alur tahapan ditunjukkan pada Gambar 3.1.",
    "Bagan alur tahapan ditunjukkan pada Gambar 3.1.")

# =====================================================================
# Sampul -> proposal
# =====================================================================
set_text(find("LAPORAN CAPSTONE PROJECT"), "PROPOSAL PENELITIAN")
set_text(find("Laporan Capstone Project sebagai luaran Mata Kuliah Capstone Project"),
         "Proposal Capstone Project sebagai luaran Mata Kuliah Capstone Project")

# =====================================================================
# A8 — bangun ulang daftar isi/tabel/gambar/lampiran
# =====================================================================
build_lists.build(doc, doc.paragraphs, {"add_para_after": add_para_after})

# Buang caption sisa yang kosong (tidak memuat teks & tidak memuat gambar).
for p in list(doc.paragraphs):
    if p.style is not None and p.style.name == "Caption" and not p.text.strip() \
            and not p._p.findall(".//" + qn("w:drawing")):
        p._p.getparent().remove(p._p)

# Minta Word memperbarui kolom PAGEREF saat dokumen dibuka (tanpa win32com).
settings = doc.settings.element
if settings.find(qn("w:updateFields")) is None:
    upd = OxmlElement("w:updateFields")
    upd.set(qn("w:val"), "true")
    settings.append(upd)

doc.save(str(OUT))

left = [norm(p.text)[:90] for p in doc.paragraphs if "BELUM ADA" in p.text]
print("saved:", OUT.name, "| paragraf:", len(doc.paragraphs), "| tabel:", len(doc.tables))
print("sisa placeholder:", len(left))
for s in left:
    print("  -", s)
