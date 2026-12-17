# -*- coding: utf-8 -*-
"""Tutup celah struktur UTS ke dalam laporan, isi diarahkan ke UI/UX, olah data, dashboard.

Celah yang ditutup:
  Bab I  : Rumusan Masalah bernomor (3 butir), Tujuan Penelitian bernomor (4 butir)
  Bab II : Tabel 2.1 Penelitian Terdahulu (10 studi), Kerangka Pemikiran + Gambar 2.1
  Bab III: Tabel 3.2 Pembagian Subset, Metrik Evaluasi + Tabel 3.3,
           Hasil Awal dan Pengujian Prototipe
  Bab IV : sub-bab Dashboard dan Pengolahan Data + Gambar 4.6
  Global : penomoran Heading 2 literal per bab + Daftar Pustaka digabung & diurutkan

Dipanggil build_laporan.py setelah Bab IV/V, sebelum build_tables (yang menyimpan).
"""
import copy
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5}

STUDI_TERDAHULU = [
    ("Kim et al. (2021)", "Multimodal deep learning untuk fault detection pada injection molding",
     "Dasar penerapan pembelajaran mendalam pada pemantauan mutu injection molding; rujukan lapisan klasifikasi."),
    ("Hu et al. (2022)", "Vision-based fault detection pada proses injection molding",
     "Landasan kelemahan inspeksi manual dan bukti sistem visi dapat menggantikannya."),
    ("Jocher et al. (2023)", "Arsitektur YOLOv8 (Ultralytics)",
     "Rujukan alternatif deteksi objek; tidak dipakai karena keluaran yang dibutuhkan verdict, bukan kotak."),
    ("Krevera Research (2024)", "Karakteristik cacat injection molding",
     "Acuan definisi short shot, flash, silver streak, dan varian cacat permukaan lain pada taksonomi."),
    ("Shi et al. (2024)", "Inspeksi cacat permukaan plastic gear (PGD-Net)",
     "Rujukan struktur dataset cacat plastik dan penanganan kelas tidak seimbang."),
    ("Zhang et al. (2024)", "Deteksi cacat injection molding berbasis YOLOv8 termodifikasi",
     "Rujukan modifikasi feature fusion dan performa deteksi pada cacat berukuran kecil."),
    ("Yuliyanto et al. (2024)", "Metode anchor-free untuk inspeksi cacat permukaan",
     "Pembanding konsep deteksi tanpa anchor, bukan basis implementasi."),
    ("Somtochukwu et al. (2024)", "Deteksi cacat real-time pada lini produksi",
     "Dasar penerapan kendali mutu otomatis di lantai produksi dan pertimbangan waktu tanggap."),
    ("Yang et al. (2024)", "Peningkatan deteksi cacat permukaan (FSNB-YOLOv8)",
     "Rujukan metrik evaluasi (precision, recall) dan penanganan cacat berukuran kecil."),
    ("Han et al. (2024)", "Deteksi cacat permukaan berbasis YOLOv8n",
     "Rujukan arsitektur ringan berkecepatan tinggi; relevan untuk perangkat tanpa GPU."),
]

REFS_BARU = [
    "Han, X., et al. (2024). YOLOv8n-GSS-based surface defect detection method. Sensors, 24(21), 6504. https://doi.org/10.3390/s24216504",
    "Hu, Y., et al. (2022). Vision-based fault-detection method for a plastic injection molding process. Journal of Intelligent Manufacturing, 33, 1-15.",
    "Jocher, G., Chaurasia, A., & Qiu, J. (2023). YOLO by Ultralytics (Version 8.0.0) [Computer software]. GitHub. https://github.com/ultralytics/ultralytics",
    "Kim, G., Choi, J. G., Ku, M., Cho, H., & Lim, S. (2021). A multimodal deep learning-based fault detection model for a plastic injection molding process. IEEE Access, 9, 132455-132467. https://doi.org/10.1109/ACCESS.2021.3115665",
    "Krevera Research. (2024). Common injection molding defects and how to detect them. Krevera Reports. https://krevera.com/resources/common-injection-molding-defects",
    "Shi, Z., Fang, Y., & Song, H. (2024). Intelligent inspection method and system of plastic gear surface defects based on adaptive sample weighting deep learning model. Sensors, 24(14), 4660. https://doi.org/10.3390/s24144660",
    "Somtochukwu, E. E., et al. (2024). Defect detection in manufacturing: Leveraging YOLOv8 for real-time quality control on production lines. Journal of Computer Science and Software Applications, 4(5).",
    "Yang, Y., et al. (2024). FSNB-YOLOv8: Improvement of object detection model for surface defect detection in industrial assembly systems. Applied Sciences, 14(17), 7913. https://doi.org/10.3390/app14177913",
    "Yuliyanto, S., Amani, N. F., Akhyar, F., & Usman, K. (2024). Sistem inspeksi permukaan baja berbasis deep learning menggunakan metode anchor-free. Jurnal Ilmiah Teknologi Informasi Terapan, 10(2), 112-120.",
    "Zhang, R., Li, Y., & Guan, Z. (2024). Research on injection molded parts defect detection algorithm based on multiplicative feature fusion and improved attention mechanism. Scientific Reports, 14(1), 31201. https://doi.org/10.1038/s41598-024-81430-x",
]


def build(doc, paras, helpers):
    find_heading = helpers["find_heading"]
    replace_para_text = helpers["replace_para_text"]
    add_para_after = helpers["add_para_after"]
    set_cell_text = helpers["set_cell_text"]
    set_table_header = helpers["set_table_header"]
    FIG = helpers["FIG"]

    JUST = dict(size=11, space_after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY)

    def make_table(anchor_p, headers, rows, widths, fontsize=10):
        t = doc.add_table(rows=1, cols=len(headers))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_header(t, headers)
        for r in rows:
            cells = t.add_row().cells
            for j, val in enumerate(r):
                set_cell_text(cells[j], str(val), size=fontsize,
                              align=WD_ALIGN_PARAGRAPH.CENTER if j == 0 else WD_ALIGN_PARAGRAPH.LEFT)
        for row in t.rows:
            for j, w in enumerate(widths):
                row.cells[j].width = Cm(w)
        anchor_p._p.addnext(t._tbl)
        spacer = copy.deepcopy(anchor_p._p)
        t._tbl.addnext(spacer)
        sp = Paragraph(spacer, anchor_p._parent)
        for r in list(sp.runs):
            r._r.getparent().remove(r._r)
        sp.paragraph_format.space_after = Pt(6)
        return sp

    def heading2_before(anchor_p, text):
        hp = add_para_after(anchor_p, text, size=13, bold=True, space_after=6, style="Heading 2")
        _strip_num(hp)
        anchor_p._p.addprevious(hp._p)
        return hp

    def heading2_after(anchor_p, text):
        hp = add_para_after(anchor_p, text, size=13, bold=True, space_after=6, style="Heading 2")
        _strip_num(hp)
        return hp

    def _strip_num(p):
        pPr = p._p.find(qn("w:pPr"))
        if pPr is not None:
            for tag in ("w:numPr", "w:outlineLvl"):
                for el in pPr.findall(qn(tag)):
                    pPr.remove(el)

    def last_body_para(heading_idx):
        k = heading_idx + 1
        last = paras[heading_idx + 1]
        while k + 1 < len(paras) and not paras[k + 1].style.name.startswith("Heading"):
            k += 1
            last = paras[k]
        return last

    def cap_para(anchor_p, text):
        cp = add_para_after(anchor_p, text, size=11, align=WD_ALIGN_PARAGRAPH.CENTER,
                            space_after=4, style="Caption")
        for r in list(cp.runs):
            r.bold = True
        return cp

    def numbered(anchor_p, items):
        last = anchor_p
        for it in items:
            last = add_para_after(last, it, size=11, space_after=4,
                                  align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        return last

    # ==================================================================
    # BAB I — Rumusan Masalah & Tujuan Penelitian
    # ==================================================================
    i = find_heading("BAB I")
    j = find_heading("Identifikasi Permasalahan", i)
    replace_para_text(paras[j], "Rumusan Masalah")
    intro = paras[j + 1]
    replace_para_text(intro, "Berdasarkan uraian pada latar belakang, rumusan masalah Capstone ini "
                             "ditetapkan sebagai berikut:")
    numbered(intro, [
        "1. Bagaimana merancang antarmuka kiosk inspeksi yang dapat dibaca dan dioperasikan operator "
        "lantai produksi tanpa latar belakang teknis, serta menyajikan verdict mutu beserta alasannya "
        "dalam satu layar?",
        "2. Bagaimana mengolah dan memvalidasi 2.234 citra produksi nyata menjadi kontrak data yang "
        "konsisten, yaitu lima kelas cacat ditambah satu kelas OK yang seragam pada seluruh berkas "
        "model, basis pengetahuan, dan antarmuka?",
        "3. Bagaimana merancang dashboard rekapitulasi mutu yang angkanya konsisten, yaitu total selalu "
        "sama dengan jumlah OK ditambah NG, sehingga dapat dipakai supervisor untuk memantau tren dan "
        "mengaudit keputusan antar-shift?",
    ])

    j = find_heading("Tujuan Pengembangan", i)
    replace_para_text(paras[j], "Tujuan Penelitian")
    tp = paras[j + 1]
    replace_para_text(tp, "Sejalan dengan rumusan masalah, tujuan penelitian ini adalah:")
    numbered(tp, [
        "1. Merancang antarmuka kiosk inspeksi mutu berbasis prinsip keterbacaan jarak jauh dan rasio "
        "data-ink tinggi, mencakup layar utama, panel keterangan, dan alur keputusan operator.",
        "2. Menyusun pipeline pengolahan data dari audit integritas berkas, penyeragaman taksonomi, "
        "hingga pembagian subset latih, validasi, dan uji yang dapat direproduksi.",
        "3. Membangun dashboard rekapitulasi mutu yang menyajikan total, OK, NG, sebaran kelas cacat, "
        "dan rekapitulasi verdict dengan angka yang konsisten terhadap data sumber.",
        "4. Menguji kegunaan antarmuka dan konsistensi angka dashboard, lalu melaporkan hasilnya apa "
        "adanya sebagai dasar perbaikan pada Tugas Akhir.",
    ])

    # ==================================================================
    # BAB II — Penelitian Terdahulu + Tabel 2.1
    # ==================================================================
    ii = find_heading("BAB II")
    j = find_heading("Studi Terkait", ii)
    replace_para_text(paras[j], "Penelitian Terdahulu")
    cap = cap_para(last_body_para(j),
                   "Tabel 2.1 Ringkasan Penelitian Terdahulu dan Posisi Penelitian")
    make_table(cap, ["No", "Penulis & Tahun", "Fokus Penelitian", "Relevansi dengan Penelitian Ini"],
               [(str(n + 1), a, f, c) for n, (a, f, c) in enumerate(STUDI_TERDAHULU)],
               [1.2, 4.2, 5.4, 6.2], fontsize=9)

    # ==================================================================
    # BAB II — Kerangka Pemikiran + Gambar 2.1
    # ==================================================================
    anchor = find_heading("Alternatif Solusi", ii)
    hp = heading2_before(paras[anchor], "Kerangka Pemikiran")
    body = add_para_after(hp,
        "Kerangka pemikiran menghubungkan empat simpul utama. Simpul pertama adalah masalah nyata di "
        "lantai produksi: inspeksi manual yang lambat, subjektif, dan tidak terekam. Simpul kedua "
        "adalah pengolahan data, yaitu audit integritas 2.234 citra produksi dan penyeragaman "
        "taksonomi lima kelas cacat ditambah satu kelas OK. Simpul ketiga adalah lapisan keputusan, "
        "yang menerjemahkan keluaran model klasifikasi menjadi skor dan verdict yang dapat "
        "ditelusuri. Simpul keempat adalah antarmuka dan dashboard, tempat operator dan supervisor "
        "menerima keputusan beserta rekapitulasinya. Seluruh rangkaian ditutup oleh evaluasi, baik "
        "metrik klasifikasi maupun uji kegunaan antarmuka dan konsistensi angka. Alur ini disajikan "
        "pada Gambar 2.1.", **JUST)
    ip = add_para_after(body, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    ip.add_run().add_picture(str(FIG / "gambar_2_1_kerangka_pemikiran.png"), width=Cm(14.5))
    add_para_after(ip, "Gambar 2.1 Kerangka Pemikiran Penelitian", size=11,
                   align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10, style="Caption")

    # ==================================================================
    # BAB III — Tabel subset, Metrik Evaluasi, Hasil Awal
    # ==================================================================
    iii = find_heading("BAB III")
    anchor32 = None
    for p in doc.paragraphs:
        if p.style.name.startswith("Heading"):
            continue
        if "Pembagian data untuk pelatihan dan pengujian" in p.text:
            anchor32 = p
            break
    if anchor32 is not None:
        cap32 = cap_para(anchor32, "Tabel 3.2 Rencana Pembagian Subset Data")
        make_table(cap32, ["Subset", "Proporsi", "Jumlah Citra", "Fungsi"],
                   [("Latih", "80%", "1.787", "Pelatihan kepala klasifikasi di atas fitur DINOv2"),
                    ("Validasi", "10%", "224", "Pemilihan ambang dan pemeriksaan checkpoint"),
                    ("Uji", "10%", "223", "Evaluasi akhir precision, recall, dan F1"),
                    ("Total", "100%", "2.234", "Seluruh citra produksi tervalidasi")],
                   [2.8, 2.4, 2.8, 8.8], fontsize=10)

    j = find_heading("Metode Pengujian", iii)
    hp = heading2_after(last_body_para(j), "Metrik Evaluasi")
    body = add_para_after(hp,
        "Karena sistem ini melakukan klasifikasi tingkat gambar, metrik yang dipakai adalah akurasi, "
        "precision, recall, dan F1 untuk setiap kelas cacat maupun rata-rata makro. Metrik deteksi "
        "objek seperti mAP tidak dipakai karena sistem tidak menghasilkan kotak pembatas. Untuk "
        "lapisan antarmuka ditambahkan dua ukuran non-model, yaitu waktu pengambilan keputusan per "
        "unit dan tingkat keberhasilan operator menyelesaikan tugas tanpa bantuan. Definisi tiap "
        "metrik dirumuskan pada Tabel 3.3.", **JUST)
    cap33 = cap_para(body, "Tabel 3.3 Definisi Metrik Evaluasi")
    hp2 = heading2_after(make_table(cap33, ["Metrik", "Formula / Definisi", "Keterangan"],
                                    [("Accuracy", "Benar / Total", "Proporsi keseluruhan prediksi yang sesuai label"),
                                     ("Precision", "TP / (TP + FP)", "Ketepatan prediksi positif; menekan false reject"),
                                     ("Recall", "TP / (TP + FN)", "Kemampuan menangkap seluruh cacat; menekan lolos cacat"),
                                     ("F1-score", "2PR / (P + R)", "Keseimbangan precision dan recall pada kelas tidak seimbang"),
                                     ("Waktu keputusan", "Detik per unit", "Kecepatan operator menyelesaikan satu keputusan mutu"),
                                     ("Keberhasilan tugas", "Tugas selesai / total tugas", "Proporsi tugas inspeksi yang selesai tanpa bantuan operator lain")],
                                    [3.3, 4.5, 8.8], fontsize=10),
                        "Hasil Awal dan Pengujian Prototipe")
    body = add_para_after(hp2,
        "Antarmuka kiosk sudah berjalan pada satu layar dan telah diuji dengan citra produksi nyata "
        "dari dua part. Layar utama menampilkan umpan citra, verdict NG pada kasus short shot, dan "
        "tiga angka agregat, sedangkan panel keterangan menampilkan kelas cacat, kategori, tingkat "
        "keparahan, luas area, keyakinan model, serta tindakan yang disarankan. Pengujian awal "
        "menunjukkan dua hal. Pertama, angka agregat pada antarmuka konsisten dengan data sumber, "
        "yaitu 1.245 OK ditambah 989 NG sama dengan 2.234 citra. Kedua, panel keterangan dapat "
        "menampilkan rincian lengkap tanpa pemotongan teks pada resolusi layar kiosk yang dipakai.",
        **JUST)
    add_para_after(body,
        "Keterbatasan pengujian awal dinyatakan terbuka: checkpoint model klasifikasi belum memberi "
        "keluaran yang dapat dipertanggungjawabkan sehingga metrik akurasi, precision, recall, dan F1 "
        "belum dilaporkan pada dokumen ini. Yang sudah tervalidasi adalah lapisan pengolahan data, "
        "mesin aturan, pencarian hibrida pada basis pengetahuan, dan antarmuka kiosk. Perbaikan "
        "checkpoint dijadwalkan pada Tugas Akhir dan metrik akan dilaporkan ulang setelah verifikasi "
        "bobot model selesai.", **JUST)

    # ==================================================================
    # BAB IV — Dashboard dan Pengolahan Data + Gambar 4.6 (sub-bab terakhir BAB IV)
    # ==================================================================
    iv = find_heading("BAB IV")
    anchor4 = find_heading("BAB V")
    hp = heading2_before(paras[anchor4], "Dashboard dan Pengolahan Data")
    body = add_para_after(hp,
        "Dashboard rekapitulasi disusun sebagai lapisan terpisah dari layar kiosk. Pemisahan ini "
        "dilakukan karena dua pengguna memiliki kebutuhan berbeda: operator membutuhkan verdict per "
        "unit dalam hitungan detik, sedangkan supervisor membutuhkan agregat dan tren antar-shift. "
        "Dashboard memuat empat kartu indikator utama, yaitu total citra, jumlah OK, jumlah NG, dan "
        "persentase NG. Di bawahnya disajikan sebaran jumlah per kelas cacat dan rekapitulasi verdict "
        "keputusan. Rancangan tata letaknya ditunjukkan pada Gambar 4.6.", **JUST)
    ip = add_para_after(body, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    ip.add_run().add_picture(str(FIG / "gambar_4_6_dashboard_wireframe.png"), width=Cm(15.5))
    cap46 = add_para_after(ip, "Gambar 4.6 Rancangan Dashboard Rekapitulasi Mutu", size=11,
                           align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8, style="Caption")
    add_para_after(cap46,
        "Pengolahan data menjadi prasyarat dashboard, karena angka yang salah pada sumber akan "
        "terbawa ke seluruh tampilan. Prosedurnya lima tahap: audit integritas berkas, penyeragaman "
        "taksonomi pada berkas kontrak data, pemetaan jumlah per part, pembagian subset latih, "
        "validasi, dan uji, lalu rekapitulasi otomatis jumlah per kelas. Pemeriksaan silang "
        "dijalankan pada setiap tahap dengan aturan sederhana namun tegas, yaitu jumlah OK ditambah "
        "jumlah NG harus sama dengan total, dan jumlah seluruh kelas cacat harus sama dengan jumlah "
        "NG. Aturan inilah yang menjadikan angka dashboard dapat diaudit, bukan sekadar ditampilkan.",
        **JUST)

    # ==================================================================
    # DAFTAR PUSTAKA — gabung 10 studi UTS, urut A-Z
    # ==================================================================
    dp = find_heading("DAFTAR PUSTAKA")
    k = dp + 1
    ref_ps = []
    while k < len(paras) and not paras[k].style.name.startswith("Heading"):
        if paras[k].text.strip():
            ref_ps.append(paras[k])
        k += 1
    merged = sorted(set([p.text.strip() for p in ref_ps] + REFS_BARU), key=str.lower)
    tail = ref_ps[-1]
    for txt in merged:
        tail = add_para_after(tail, txt, **JUST)
    for p in ref_ps:
        p._p.getparent().remove(p._p)
    print("celah UTS ditutup; daftar pustaka:", len(merged), "entri")
    return {"refs": len(merged)}


def renumber(doc):
    """Nomor literal Heading 2 per bab (1.1, 1.2, ...), buang numPr warisan."""
    # Buang numPr dari style Heading 2 (bawaan template numId=6): jika dibiarkan,
    # Word tetap memunculkan penomoran legal (4.1, 4.2, ...) di DAFTAR ISI.
    for sn in ("Heading 2", "Heading 3", "Heading 1"):
        try:
            st_el = doc.styles[sn].element
        except KeyError:
            continue
        ppr = st_el.find(qn("w:pPr"))
        if ppr is not None:
            for el in ppr.findall(qn("w:numPr")):
                ppr.remove(el)
    bab = None
    n = 0
    m3 = 0
    for p in doc.paragraphs:
        st = p.style.name
        txt = p.text.strip()
        if st == "Heading 1":
            flat = " ".join(txt.upper().split())
            bab, n, m3 = None, 0, 0
            parts = flat.split()
            if len(parts) >= 2 and parts[0] == "BAB":
                bab = ROMAN.get(parts[1])
            continue
        if st == "Heading 2" and bab is not None:
            m3 = 0
            pPr = p._p.find(qn("w:pPr"))
            if pPr is not None:
                for tag in ("w:numPr", "w:outlineLvl"):
                    for el in pPr.findall(qn(tag)):
                        pPr.remove(el)
            n += 1
            title = txt
            head = title.split(" ", 1)[0]
            if head and head[0].isdigit() and "." in head and " " in title:
                title = title.split(" ", 1)[1]
            new = f"{bab}.{n} {title}"
            if new != txt:
                if p.runs:
                    p.runs[0].text = new
                    for r in p.runs[1:]:
                        r.text = ""
                else:
                    p.add_run(new)
        elif st == "Heading 3":
            pPr = p._p.find(qn("w:pPr"))
            if pPr is not None:
                for el in pPr.findall(qn("w:numPr")):
                    pPr.remove(el)
            if bab is not None:
                m3 += 1
                title = txt
                head = title.split(" ", 1)[0]
                # buang nomor lama berbentuk x.y.z
                if head.count(".") == 2 and head.replace(".", "").isdigit():
                    title = title.split(" ", 1)[1] if " " in title else ""
                new3 = f"{bab}.{n}.{m3} {title}".strip()
                if new3 != txt:
                    if p.runs:
                        p.runs[0].text = new3
                        for r in p.runs[1:]:
                            r.text = ""
                    else:
                        p.add_run(new3)
    print("heading 2 dinomori ulang per bab")
