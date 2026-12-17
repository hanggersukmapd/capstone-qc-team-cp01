# -*- coding: utf-8 -*-
"""Bagian 3 dari build_laporan.py — Bab IV, Bab V, Daftar Pustaka."""
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT


def build(doc, paras, helpers):
    find_heading = helpers["find_heading"]
    img_para_after = helpers["img_para_after"]
    replace_para_text = helpers["replace_para_text"]
    add_para_after = helpers["add_para_after"]
    set_image = helpers["set_image"]
    set_cell_text = helpers["set_cell_text"]
    shade = helpers["shade"]
    set_table_header = helpers["set_table_header"]
    FIG = helpers["FIG"]

    chain = helpers["chain"]
    B = helpers["B"]

    # =====================================================================
    # BAB IV
    # =====================================================================
    iv = find_heading("BAB IV")

    # --- 4.1 Gambaran Sistem
    j = find_heading("Gambaran Sistem", iv)
    # 4.1.1 Kondisi Sistem Saat Ini
    jj = find_heading("Kondisi Sistem Saat Ini", iv)
    replace_para_text(paras[jj + 1],
        "Sebelum sistem ini dikembangkan, inspeksi mutu dilakukan secara visual oleh operator pada "
        "setiap produk yang keluar dari mesin injection molding. Operator memeriksa cacat seperti "
        "short shot, flash, silver streak, filter media over, dan minus collar dengan mata telanjang, "
        "kemudian memutuskan produk diterima, diperiksa ulang, atau ditolak. Keputusan ini tidak "
        "tercatat secara terstruktur dan sangat bergantung pada pengalaman serta kondisi operator, "
        "sehingga sulit dibandingkan antar-shift dan diaudit. Belum ada mekanisme untuk menghubungkan "
        "temuan cacat dengan pengetahuan proses (penyebab dan tindakan perbaikan) pada saat "
        "keputusan diambil. Diagram 4.1 menggambarkan proses berjalan tersebut.")
    # Gambar 4.1 tetap apa adanya (gambar template)

    # --- 4.1.2 Target Produk
    jj = find_heading("Target Produk", iv)
    replace_para_text(paras[jj + 1],
        "Target produk adalah kiosk inspeksi yang membantu operator mengambil keputusan mutu secara "
        "konsisten. Fungsi utamanya: (1) menerima citra produk dan menampilkan verdict ACCEPT, "
        "REVIEW, atau REJECT beserta skor 0-100; (2) menampilkan kelas cacat, tingkat keparahan, dan "
        "luas area; (3) menyajikan rekomendasi penyebab dan tindakan perbaikan dari basis "
        "pengetahuan; dan (4) menampilkan rekapitulasi sederhana (total, OK, NG, waktu cacat "
        "terakhir) untuk memantau tren antar-shift. Pengguna utama adalah operator lini dan "
        "supervisor; keduanya tidak memerlukan pengetahuan teknis pembelajaran mesin.")

    # --- 4.1.3 Gambaran Umum Produk
    jj = find_heading("Gambaran Umum Produk", iv)
    replace_para_text(paras[jj + 1],
        "Produk berupa antarmuka web kiosk yang berjalan pada satu layar di area inspeksi. Umpan "
        "kamera atau citra produk dikirim ke layanan inferensi, model mengklasifikasikannya ke "
        "salah satu dari enam kelas (lima cacat dan OK), mesin aturan mengubah hasil menjadi "
        "keputusan, dan antarmuka menampilkan keputusan beserta panel keterangan yang berisi "
        "rincian cacat dan rekomendasi. Arsitektur sistem ditunjukkan pada Gambar 4.2.")
    set_image(img_para_after(jj + 1),
              FIG / "gambar_4_2_arsitektur_sistem.png", 15.5)

    # --- 4.2 Analisis Kebutuhan
    j = find_heading("Analisis Kebutuhan", iv)
    # Karakteristik Pengguna
    jj = find_heading("Karakteristik Pengguna", iv)
    replace_para_text(paras[jj + 1],
        "Pengguna sistem dikelompokkan menjadi dua. Operator lini adalah pengguna utama yang "
        "berinteraksi dengan kiosk untuk melihat verdict dan rincian cacat; kebutuhannya adalah "
        "tampilan ringkas dan instruksi tindakan yang jelas. Supervisor menggunakan rekapitulasi "
        "untuk memantau tren mutu dan mengaudit keputusan; kebutuhannya adalah angka yang konsisten, "
        "waktu tercatat, dan jejak penjelasan tiap keputusan. Kedua peran memiliki akses baca yang "
        "sama terhadap hasil inspeksi; tidak ada peran dengan hak tulis data hasil kecuali melalui "
        "alur yang telah ditetapkan.")
    # Functional Requirements
    jj = find_heading("Functional Requirements", iv)
    replace_para_text(paras[jj + 1],
        "Kebutuhan fungsional sistem dirinci sebagai berikut. FR-1 sistem menerima citra produk dan "
        "menjalankan klasifikasi ke salah satu dari enam kelas. FR-2 sistem menampilkan verdict "
        "ACCEPT/REVIEW/REJECT dan skor 0-100. FR-3 sistem menampilkan kelas cacat, tingkat "
        "keparahan, luas area, dan keyakinan model. FR-4 sistem menampilkan rekapitulasi total, OK, "
        "NG, dan waktu cacat terakhir. FR-5 sistem menyajikan rekomendasi penyebab dan tindakan "
        "perbaikan dari basis pengetahuan. FR-6 sistem menampilkan panel keterangan yang merinci "
        "hasil deteksi untuk satu produk yang dipilih. FR-7 sistem mencatat waktu setiap keputusan "
        "untuk keperluan audit.")
    # Non-Functional Requirements
    jj = find_heading("Non-Functional Requirements", iv)
    replace_para_text(paras[jj + 1],
        "Kebutuhan non-fungsional: NFR-1 antarmuka harus terbaca pada jarak berdiri dan pencahayaan "
        "lantai produksi (kontras tinggi, teks besar). NFR-2 waktu tanggap inferensi per citra "
        "sedapat mungkin di bawah satu detik pada perangkat yang tersedia. NFR-3 seluruh angka yang "
        "ditampilkan harus konsisten dengan data sumber. NFR-4 hasil keputusan harus dapat "
        "ditelusuri (explainable), tidak menampilkan angka tanpa alasan. NFR-5 sistem harus mudah "
        "dipasang ulang dan versinya terdokumentasi melalui Git dan berkas kebutuhan.")

    # --- 4.3 Desain dan Arsitektur Produk
    j = find_heading("Desain dan Arsitektur Produk", iv)
    replace_para_text(paras[j + 1],
        "Arsitektur sistem terbagi empat lapis. Lapis data berisi citra produk dan basis pengetahuan "
        "berupa berkas Markdown per kelas cacat. Lapis model memuat ekstraktor fitur DINOv2 dan "
        "kepala klasifikasi yang menghasilkan skor per kelas. Lapis keputusan memuat mesin aturan "
        "yang menerjemahkan keluaran model menjadi skor dan verdict, serta modul RAG yang "
        "menghasilkan rekomendasi dari basis pengetahuan. Lapis antarmuka memuat kiosk web yang "
        "menampilkan hasil. Layanan FastAPI menjadi perantara antara antarmuka dan lapisan "
        "di belakangnya. Alur data: citra masuk, model mengklasifikasi, mesin aturan menentukan "
        "verdict, RAG mengambil rekomendasi, antarmuka menampilkan semuanya. Gambar 4.3 "
        "merangkum arsitektur ini.")
    # Gambar 4.3 caption template — cek gambar ada
    # 4.4 Implementasi
    j = find_heading("Implementasi", iv)
    replace_para_text(paras[j + 1],
        "Implementasi dimulai dari kontrak data bersama yang disepakati seluruh anggota, dilanjutkan "
        "model klasifikasi, mesin aturan, modul RAG, hingga antarmuka kiosk. Kontrak data "
        "menetapkan lima kelas cacat dan satu kelas OK serta memetakan tiap kelas ke kode, kategori, "
        "tingkat keparahan, dan warna yang konsisten di seluruh berkas. Pada lapisan model, "
        "keluaran dibatasi pada keputusan tingkat gambar, bukan lokalisasi piksel. Pada lapisan "
        "keputusan, mesin aturan mengubah daftar cacat menjadi skor 0-100 dan salah satu dari "
        "ACCEPT, REVIEW, atau REJECT, dengan setiap keputusan dapat ditelusuri ke aturan pemicu. "
        "Pada lapisan RAG, rekomendasi dihasilkan dari basis pengetahuan melalui pencarian hibrida "
        "BM25 dan dense embedding dengan RRF, lalu disusun menjadi kalimat tindakan oleh model "
        "bahasa lokal. Antarmuka kiosk menampilkan umpan kamera, verdict, tiga angka agregat, dan "
        "tombol keterangan yang membuka panel rincian.")
    p = paras[j + 1]
    p = chain(p, [
        ("Gambar 4.4 memperlihatkan layar utama kiosk pada saat terdeteksi cacat short shot. "
         "Verteks ditandai NG, umpan menampilkan citra produk yang diambil dari data produksi, dan "
         "panel sisi menampilkan total, OK, NG, serta waktu cacat terakhir. Tata letak memakai "
         "keputusan kontras tinggi agar terbaca dari jarak jauh, sesuai prinsip desain pada Bab II.",
         B),
    ])
    # Gambar 4.4 -> kiosk_ng (tangkap sebelum chain)
    img44 = img_para_after(j + 1)
    set_image(img44, FIG / "gambar_4_4_kiosk_ng.png", 15.5)

    # --- 4.5 Pengujian dan Evaluasi
    j = find_heading("Pengujian dan Evaluasi", iv)
    replace_para_text(paras[j + 1],
        "Pengujian dilakukan pada tiga tingkatan sesuai Bab III. Pengujian unit mengecek mesin "
        "aturan dan pencarian hibrida: mesin aturan harus menelusuri setiap verdict ke aturan "
        "pemicu dan menghasilkan skor dalam rentang 0-100, sedangkan pencarian hibrida harus "
        "mengembalikan dokumen yang relevan untuk query kelas cacat. Pengujian fungsional mengecek "
        "antarmuka dengan skenario citra cacat dan citra baik, memastikan verdict, panel "
        "keterangan, dan angka agregat konsisten. Panel keterangan pada Gambar 4.5 menampilkan "
        "rincian untuk satu produk: kelas cacat short shot, kategori dimensional, tingkat keparahan "
        "kritis, luas 3,40%, keyakinan 92%, tindakan rework/scrap, serta rekomendasi dari basis "
        "pengetahuan.")
    p = paras[j + 1]
    p = chain(p, [
        ("Hasil pengujian model dan sistem dirangkum pada Tabel 4.1. Tabel menyajikan distribusi "
         "kelas pada data, hasil metrik model, dan status tiap item. Perlu ditekankan bahwa metrik "
         "model dilaporkan apa adanya; bila checkpoint model bermasalah sehingga keluarannya tidak "
         "bermakna, hal itu ditulis sebagai temuan pada kolom keterangan, bukan ditutup-tutupi.",
         B),
    ])
    # Gambar 4.5 -> kiosk_keterangan (disisipkan setelah paragraf p)
    # tabel 4.1
    # =====================================================================
    # Bab V
    # =====================================================================
    v = find_heading("BAB V")
    j = find_heading("Kesimpulan", v)
    replace_para_text(paras[j + 1],
        "Pengembangan berhasil menghasilkan antarmuka kiosk inspeksi mutu yang menerima citra "
        "produk, menampilkan verdict ACCEPT/REVIEW/REJECT beserta skor, dan menyajikan rincian "
        "cacat serta rekomendasi dari basis pengetahuan. Kontrak data yang disepakati bersama "
        "memastikan lima kelas cacat dan satu kelas OK konsisten di seluruh berkas. Mesin aturan "
        "mampu mengubah keluaran model menjadi keputusan yang dapat ditelusuri, dan modul RAG "
        "menyajikan rekomendasi berbasis dokumen, bukan teks bebas dari model bahasa. Hasil "
        "pengujian menunjukkan bahwa integrasi antar-lapisan berjalan dan angka agregat konsisten. "
        "Keterbatasan yang ditemukan, khususnya pada perilaku checkpoint model, dicatat sebagai "
        "temuan dan menjadi bahan perbaikan pada Tugas Akhir.")
    j = find_heading("Rencana Pengembangan", v)
    replace_para_text(paras[j + 1],
        "Rencana pengembangan pada Tugas Akhir: (1) memperbaiki dan memverifikasi ulang checkpoint "
        "model agar metriknya dapat dipertanggungjawabkan; (2) menambah lokalisasi cacat sebagai "
        "pelengkap klasifikasi tanpa meninggalkan mesin aturan; (3) memperluas basis pengetahuan "
        "dan mengevaluasi kualitas rekomendasi RAG terhadap jawaban pakar; (4) menambah rekaman "
        "hasil ke penyimpanan terpusat untuk audit antar-shift; dan (5) melakukan uji lapangan di "
        "lantai produksi serta mengukur waktu tanggap dan penerimaan operator. Gambar 5.1 "
        "merangkum rencana menuju Tugas Akhir.")

    # =====================================================================
    # DAFTAR PUSTAKA
    # =====================================================================
    j = find_heading("DAFTAR PUSTAKA", v)
    refs = [
        "Bhatt, P. M., Malhan, R. K., Rajendran, P., Shah, B. C., Thakar, S., Yoon, Y. J., & Gupta, S. K. (2021). Image-based surface defect detection using deep learning: A review. Journal of Computing and Information Science in Engineering, 21(4), 040801. https://doi.org/10.1115/1.4049535",
        "Bovo, E., Wang, X. V., Lucchetta, G., & Wang, L. (2026). Evaluation of different defect-inspection setups for injection molding parts based on the deep learning method. Scientific Reports, 16, 24057. https://doi.org/10.1038/s41598-026-52635-z",
        "Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 785-794. https://doi.org/10.1145/2939672.2939785",
        "Cormack, G. V., Clarke, C. L. A., & Buttcher, S. (2009). Reciprocal rank fusion outperforms Condorcet and individual rank learning methods. Proceedings of the 32nd International ACM SIGIR Conference on Research and Development in Information Retrieval, 758-759. https://doi.org/10.1145/1571941.1572114",
        "El Ghadoui, M., Mouchtachi, A., & Majdoul, R. (2024). Smart defect detection using transfer learning in injection molding: A comparative exploration study of deep learning architectures. The International Journal of Advanced Manufacturing Technology, 133, 625-639. https://doi.org/10.1007/s00170-024-13768-5",
        "Few, S. (2012). Show me the numbers: Designing tables and graphs to enlighten (2nd ed.). Analytics Press.",
        "Ha, H., & Jeong, J. (2021). CNN-based defect inspection for injection molding using edge computing and industrial IoT systems. Applied Sciences, 11(14), 6378. https://doi.org/10.3390/app11146378",
        "ISO 9001:2026. (2026). Quality management systems - Requirements (6th ed.). International Organization for Standardization.",
        "ISO 20457:2026. (2026). Plastics moulded parts - Tolerances and acceptance conditions (2nd ed.). International Organization for Standardization.",
        "Lewis, P., Perez, E., Piktus, A., et al. (2021). Retrieval-augmented generation for knowledge-intensive NLP tasks. arXiv:2005.11401 [cs.CL]. https://doi.org/10.48550/arXiv.2005.11401",
        "Oquab, M., Darcet, T., Moutakanni, T., et al. (2024). DINOv2: Learning robust visual features without supervision. arXiv:2304.07193 [cs.CV]. https://doi.org/10.48550/arXiv.2304.07193",
        "Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You only look once: Unified, real-time object detection. IEEE Conference on Computer Vision and Pattern Recognition (CVPR), 779-788. https://doi.org/10.1109/CVPR.2016.91",
        "Tufte, E. R. (2001). The visual display of quantitative information (2nd ed.). Graphics Press.",
        "Zhou, Z.-W., Yang, H.-Y., Xu, B.-X., Ting, Y.-H., Chen, S.-C., & Jong, W.-R. (2023). Prediction of short-shot defects in injection molding by transfer learning. Applied Sciences, 13(23), 12868. https://doi.org/10.3390/app132312868",
    ]
    last = paras[j + 1]
    for r in refs:
        last = add_para_after(last, r, size=11, space_after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY)

    print("Bab IV-V + Daftar Pustaka ok")
    return {"refs": len(refs)}