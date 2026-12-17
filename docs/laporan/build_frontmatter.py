# -*- coding: utf-8 -*-
"""Isi halaman depan yang masih placeholder: Abstrak, Abstract, Kata Kunci,
dan tabel identitas pada Halaman Pernyataan serta Halaman Persetujuan.

Nama pejabat (Rektor/Dekan/Kaprodi), NIDN pembimbing/pengampu, dan Lampiran 1
sengaja TIDAK diisi — menunggu data dari penulis.
"""
from docx.enum.text import WD_ALIGN_PARAGRAPH

ABSTRAK = (
    "Inspeksi mutu produk injection molding di lantai produksi masih bergantung pada pengamatan "
    "mata operator. Cara ini lambat pada volume tinggi, melelahkan, dan menghasilkan keputusan yang "
    "berbeda antaroperator karena pencahayaan serta standar pengamatan tidak seragam. Penelitian ini "
    "mengembangkan antarmuka kiosk inspeksi visual otomatis yang menerjemahkan keluaran model "
    "klasifikasi menjadi keputusan mutu yang dapat dibaca operator tanpa latar belakang teknis, "
    "dilengkapi dashboard rekapitulasi untuk supervisor. Data yang dipakai adalah 2.234 citra "
    "produksi nyata dari dua part, terdiri atas 989 citra cacat dan 1.245 citra baik, yang diolah "
    "menjadi kontrak data dengan lima kelas cacat, yaitu short shot 266, silver streak 260, minus "
    "collar 235, flash 161, dan filter media over 67 citra, ditambah satu kelas OK. Metode "
    "pengembangan memakai siklus prototipe: audit integritas data, penyeragaman taksonomi, "
    "pengembangan layanan inferensi berbasis ekstraktor fitur DINOv2, mesin aturan yang mengubah "
    "keluaran model menjadi skor dan verdict, serta pencarian hibrida atas basis pengetahuan untuk "
    "menyajikan penyebab dan tindakan perbaikan. Hasil pengujian menunjukkan lapisan pengolahan "
    "data, mesin aturan, pencarian hibrida, dan antarmuka kiosk berjalan sesuai indikator yang "
    "ditetapkan, dan angka agregat pada seluruh tampilan konsisten dengan sumbernya, yaitu jumlah "
    "OK ditambah NG selalu sama dengan total. Keterbatasan yang ditemukan adalah checkpoint model "
    "klasifikasi belum memberikan keluaran yang dapat dipertanggungjawabkan, sehingga metrik "
    "akurasi, presisi, recall, dan F1 belum dilaporkan dan perbaikannya dijadwalkan pada Tugas "
    "Akhir."
)

ABSTRACT = (
    "Quality inspection of injection molding products on the production floor still relies on "
    "human visual assessment. This approach is slow at high volume, prone to fatigue, and produces "
    "inconsistent decisions between operators because lighting and observation standards are not "
    "uniform. This study develops an automated visual inspection kiosk interface that translates "
    "classification model output into quality decisions readable by operators without a technical "
    "background, complemented by a summary dashboard for supervisors. The dataset consists of 2,234 "
    "real production images from two parts, comprising 989 defective and 1,245 good images, "
    "processed into a data contract with five defect classes, namely short shot 266, silver streak "
    "260, minus collar 235, flash 161, and filter media over 67 images, plus one OK class. The "
    "development method follows a prototyping cycle: data integrity audit, taxonomy unification, "
    "an inference service built on the DINOv2 feature extractor, a rule engine that converts model "
    "output into scores and verdicts, and hybrid retrieval over a knowledge base to present causes "
    "and corrective actions. Test results show that the data processing layer, rule engine, hybrid "
    "retrieval, and kiosk interface operate according to the defined indicators, and the aggregate "
    "figures across all views are consistent with the source, that is the number of OK plus NG "
    "always equals the total. The identified limitation is that the classification checkpoint does "
    "not yet produce accountable output, so accuracy, precision, recall, and F1 metrics are not "
    "reported and their correction is scheduled for the final project."
)

KEYWORDS_ID = ("Kata Kunci: inspeksi visual otomatis, injection molding, DINOv2, "
               "retrieval-augmented generation, antarmuka kiosk")
KEYWORDS_EN = ("Keywords: automated visual inspection, injection molding, DINOv2, "
               "retrieval-augmented generation, kiosk interface")

IDENT = {
    "Nama": "Hangger Sukma Prima Darsono",
    "NIM": "41522010226",
    "Program Studi": "Teknik Informatika",
    "Judul Capstone": ("Sistem Inspeksi Visual Otomatis Berbasis DINOv2 dan "
                       "Retrieval-Augmented Generation untuk Klasifikasi Cacat "
                       "Produk Injection Molding"),
}
TANGGAL = "Jakarta, 6 Desember 2026"


def build(doc, paras, helpers):
    replace_para_text = helpers["replace_para_text"]

    # ---- Abstrak / Abstract / Kata Kunci --------------------------------
    n_abs = n_abs_en = 0
    for p in doc.paragraphs:
        t = p.text.strip()
        if t.startswith("Tuliskan abstrak 200"):
            replace_para_text(p, ABSTRAK)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            n_abs += 1
        elif t.startswith("Kata Kunci: 3-5"):
            replace_para_text(p, KEYWORDS_ID)
            n_abs += 1
        elif t.startswith("Write an abstract of 200"):
            replace_para_text(p, ABSTRACT)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            n_abs_en += 1
        elif t.startswith("Keywords: 3"):
            replace_para_text(p, KEYWORDS_EN)
            n_abs_en += 1

    # ---- Tabel identitas (Pernyataan & Persetujuan) ---------------------
    filled = 0
    for tb in doc.tables:
        if len(tb.columns) != 3 or len(tb.rows) != 4:
            continue
        label_col = [r.cells[0].text.strip() for r in tb.rows]
        if label_col != list(IDENT.keys()):
            continue
        for r in tb.rows:
            label = r.cells[0].text.strip()
            if label in IDENT and "…" in r.cells[2].text:
                replace_para_text(r.cells[2].paragraphs[0], IDENT[label])
                filled += 1

    # ---- Tanggal pada halaman pernyataan/persetujuan --------------------
    dates = 0
    for p in doc.paragraphs:
        t = p.text.strip()
        if t.startswith("Jakarta,") and "…" in t:
            replace_para_text(p, TANGGAL)
            dates += 1

    print(f"halaman depan: abstrak {n_abs}/2, abstract {n_abs_en}/2, identitas {filled} sel, tanggal {dates}")
    return {"abstrak": n_abs, "abstract": n_abs_en, "identitas": filled, "tanggal": dates}
