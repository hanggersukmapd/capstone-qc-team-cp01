# -*- coding: utf-8 -*-
"""Perbaikan lanjutan rev4: abstrak ID/EN, latar belakang, baris duplikat Tabel 3.1."""
import docx
from docx.oxml.ns import qn

P = ("proposals/guide_captsone/"
     "PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261217_rev4.docx")
d = docx.Document(P)
ps = d.paragraphs


def set_par_text(par, text):
    if not par.runs:
        par.add_run(text)
        return
    par.runs[0].text = text
    for r in par.runs[1:]:
        r.text = ""


# ---------- abstrak ID ----------
set_par_text(ps[40],
    "Di lantai produksi, mata operator masih menjadi tumpuan penilaian mutu produk injection molding. "
    "Pada volume tinggi cara itu lambat dan melelahkan, sementara keputusan antaroperator bisa berbeda "
    "lantaran pencahayaan maupun patokan pengamatan tidak seragam. Karena itu penelitian ini merancang "
    "sebuah antarmuka web inspeksi visual otomatis. Keluaran model klasifikasi diubah menjadi keputusan "
    "mutu yang bisa dibaca operator tanpa latar belakang teknis, dan supervisor memperoleh dashboard "
    "rekapitulasi. Sebanyak 920 citra produksi nyata dari satu part dipakai: 555 citra cacat dan 365 citra "
    "baik. Citra tersebut diolah menjadi kontrak data berisi empat kelas cacat, yaitu minus collar 235, "
    "flash 161, short shot 92, dan filter media over 67 citra, ditambah satu kelas OK. Pengembangan "
    "mengikuti siklus prototipe. Siklus tersebut mencakup audit integritas data; penyeragaman taksonomi; "
    "rancangan layanan inferensi memakai ekstraktor fitur DINOv2; mesin aturan pengubah keluaran model "
    "menjadi skor dan verdict; serta pencarian hibrida atas basis pengetahuan guna menyajikan penyebab dan "
    "tindakan perbaikan. Pengujian direncanakan pada tiga tingkatan: uji unit mesin aturan dan pencarian "
    "hibrida, uji fungsional antarmuka, serta evaluasi metrik model setelah checkpoint diverifikasi. Dua "
    "keterbatasan dinyatakan terbuka, yakni label bersifat image-level dan kelas filter media over hanya "
    "berisi 67 citra.")

# ---------- abstract EN ----------
set_par_text(ps[44],
    "On the production floor, quality assessment of injection molding products still depends on the "
    "operator's eyes. At high volume the method is slow, tiring, and operator decisions diverge because "
    "neither lighting nor observation references are uniform. This study therefore builds an automated "
    "visual inspection web interface. Classification model output is turned into quality decisions an "
    "operator without a technical background can read, while supervisors obtain a summary dashboard. A "
    "total of 920 real production images from one part are used: 555 defective and 365 good images. Those "
    "images are processed into a data contract holding four defect classes, namely minus collar 235, flash "
    "161, short shot 92, and filter media over 67 images, plus one OK class. Development follows a "
    "prototyping cycle. The cycle covers data integrity audit, taxonomy unification, an inference service "
    "design based on the DINOv2 feature extractor, a rule engine that turns model output into scores and "
    "verdicts, and hybrid retrieval over a knowledge base to present causes and corrective actions. "
    "Evaluation is planned at three levels: unit tests of the rule engine and hybrid retrieval, functional "
    "tests of the interface, and model metric evaluation once the checkpoint is verified. Two limitations "
    "are stated openly: labels are image-level, and the filter media over class holds only 67 images.")

# ---------- latar belakang P113 ----------
set_par_text(ps[113],
    "Konsistensi mutu setiap produk yang keluar dari mesin injection molding merupakan tuntutan utama "
    "industri manufaktur plastik. Sejumlah cacat fisik menjadi penyebab utama produk ditolak pada proses "
    "injeksi. Cacat tersebut adalah short shot (material tidak mengisi penuh rongga cetakan), flash "
    "(kelebihan material pada garis pemisah cetakan), filter media over, dan minus collar. Operator memang "
    "sangup menangkap cacat secara kasat mata lewat inspeksi visual manual. Namun hasilnya amat dipengaruhi "
    "kelelahan, pencahayaan, dan selisih standar antaroperator. Akibatnya keputusan diterima, diperiksa "
    "ulang, atau ditolak menjadi tidak konsisten dan sukar dipertanggungjawabkan.")

# ---------- P115 ----------
set_par_text(ps[115],
    "Proses pembuatan part berjalan pada satu lini injection molding. Bahan bijih plastik dilelehkan, "
    "diinjeksikan ke rongga cetakan, didinginkan, lalu part dikeluarkan dan diperiksa. Pada alur tersebut, "
    "cacat fisik seperti short shot, minus collar, flash, dan filter media over muncul sebagai akibat "
    "parameter proses yang bergeser, bukan akibat kesalahan perakitan (Bovo dkk., 2026). Karena itu, "
    "keputusan menerima atau menolak produk harus diambil tepat setelah part keluar dari cetakan, sebelum "
    "produk masuk ke proses berikutnya.")

# ---------- hapus baris duplikat Tabel 3.1 (row 7 "Total ... 2.234") ----------
t = d.tables[4]
if len(t.rows) > 7:
    tr = t.rows[7]._tr
    tr.getparent().remove(tr)

# ---------- rapikan grid tabel (7 -> 6 kolom) ----------
tbl = t._tbl
grid = tbl.find(qn('w:tblGrid'))
if grid is not None:
    cols = grid.findall(qn('w:gridCol'))
    if len(cols) > 6:
        grid.remove(cols[-1])

d.save(P)
print("OK: tabel 3.1 rows =", len(d.tables[4].rows))
