# -*- coding: utf-8 -*-
"""Bagian 2 dari build_laporan.py — Bab II s.d. Daftar Pustaka.

Diimpor oleh build_laporan.py setelah Bab I ditulis.
"""
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph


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

    def chain(p, items):
        """Tambah beberapa paragraf berurutan setelah p. items = [(text, kwargs), ...]"""
        last = p
        for text, kw in items:
            last = add_para_after(last, text, **kw)
        return last

    B = dict(size=11, space_after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY)

    # =====================================================================
    # BAB II
    # =====================================================================
    ii = find_heading("BAB II")

    # --- 2.1 Landasan Teori
    j = find_heading("Landasan Teori", ii)
    replace_para_text(paras[j + 1],
        "Landasan teori pada bab ini menjelaskan komponen teknis yang dipakai sistem, yaitu "
        "klasifikasi citra berbasis deep learning, model DINOv2 sebagai ekstraktor fitur, mesin "
        "aturan untuk keputusan mutu, pendekatan Retrieval-Augmented Generation (RAG) dengan "
        "hybrid search, serta standar mutu ISO yang menjadi acuan penerimaan produk. Teori disusun "
        "hanya pada bagian yang benar-benar dipakai implementasi, bukan sebagai tinjauan umum.")
    p = paras[j + 1]
    p = chain(p, [
        ("2.1.1 Klasifikasi Citra dan Perbedaannya dengan Deteksi Objek", dict(size=11, bold=True, space_after=4)),
        ("Deteksi objek menghasilkan kotak pembatas (bounding box) beserta label untuk setiap objek "
         "pada citra, sedangkan klasifikasi citra memberikan satu label untuk keseluruhan citra. "
         "Bhatt dkk. (2021) memetakan pendekatan inspeksi permukaan berbasis deep learning ke dalam "
         "tiga perspektif, dan menegaskan bahwa pilihan antara klasifikasi dan deteksi bergantung "
         "pada apakah pengguna membutuhkan lokasi cacat atau hanya keputusan ada-tidaknya cacat. "
         "Sistem ini memilih klasifikasi karena keputusan yang dibutuhkan operator adalah verdict "
         "mutu per unit produk, sedangkan penjelasan (explainability) diberikan melalui aturan "
         "keputusan dan rujukan pengetahuan, bukan melalui koordinat piksel.", B),
        ("2.1.2 DINOv2 sebagai Ekstraktor Fitur Self-Supervised", dict(size=11, bold=True, space_after=4)),
        ("DINOv2 adalah model vision transformer yang dilatih tanpa anotasi (self-supervised) pada "
         "kumpulan citra besar, sehingga menghasilkan representasi visual yang kuat dan tahan "
         "terhadap perbedaan domain (Oquab dkk., 2024). Keunggulan ini relevan untuk data pabrik "
         "yang jumlahnya terbatas dan bervariasi antar-part: fitur DINOv2 dapat dipakai langsung "
         "dengan pelatihan ringan di atasnya, tanpa memerlukan dataset anotasi sebesar pelatihan "
         "dari nol. El Ghadoui dkk. (2024) menunjukkan bahwa transfer learning pada injection "
         "molding mencapai akurasi 92%, recall 100%, dan F1 90% dengan dataset terbatas, sementara "
         "Zhou dkk. (2023) melaporkan akurasi 90,2% hingga 94,4% khusus untuk cacat short shot "
         "menggunakan transfer learning. Kedua hasil tersebut menjadi dasar pemilihan pendekatan "
         "berbasis fitur pra-latih alih-alih pelatihan penuh.", B),
        ("2.1.3 Mesin Aturan dan Skor Keputusan", dict(size=11, bold=True, space_after=4)),
        ("Keluaran model probabilistik tidak dapat langsung dipakai sebagai keputusan mutu, karena "
         "ambang tunggal tidak mampu membedakan cacat ringan dari cacat kritis. Sistem ini memakai "
         "mesin aturan yang mengubah daftar cacat terdeteksi menjadi skor 0-100 dan salah satu dari "
         "tiga keputusan: ACCEPT, REVIEW, atau REJECT. Aturan mempertimbangkan tiga faktor, yaitu "
         "tingkat keparahan (severity) tiap kelas, keyakinan model, dan luas area cacat. Skor "
         "kemudian dibatasi (capped) menurut kategori keputusan agar konsisten dengan verdict. "
         "Pendekatan aturan eksplisit dipilih karena setiap keputusan dapat ditelusuri ke aturan "
         "yang memicunya, sehingga memenuhi kebutuhan explainability; sebagai pembanding terhadap "
         "model pembelajaran mesin tabular, XGBoost (Chen & Guestrin, 2016) dirujuk sebagai "
         "alternatif yang tidak dipakai pada tahap ini.", B),
        ("2.1.4 Retrieval-Augmented Generation dan Hybrid Search", dict(size=11, bold=True, space_after=4)),
        ("RAG menggabungkan model bahasa (parametrik) dengan indeks pengetahuan eksternal "
         "(non-parametrik) sehingga jawaban dihasilkan dari dokumen yang benar-benar diambil, bukan "
         "dari ingatan model semata (Lewis dkk., 2021). Sistem ini menerapkan RAG untuk menghasilkan "
         "rekomendasi penyebab dan tindakan perbaikan cacat, dengan basis pengetahuan berupa berkas "
         "Markdown per kelas cacat. Pencarian dilakukan secara hibrida: BM25 untuk kecocokan leksikal "
         "dan dense embedding untuk kemiripan semantik, lalu hasil kedua peringkat digabung dengan "
         "Reciprocal Rank Fusion (Cormack dkk., 2009). RRF dipilih karena tidak memerlukan "
         "normalisasi skor antar-metode dan terbukti lebih baik daripada penggabungan peringkat "
         "lainnya.", B),
        ("2.1.5 Standar Mutu Produk Cetak", dict(size=11, bold=True, space_after=4)),
        ("Acuan penerimaan produk memakai dua standar. ISO 9001:2026 menjadi kerangka sistem "
         "manajemen mutu, termasuk cara rekaman mutu disusun dan diaudit. ISO 20457:2026 mengatur "
         "toleransi dan kondisi penerimaan produk plastik cetak, yang menjadi dasar pembedaan produk "
         "OK dari produk cacat. Perlu dicatat bahwa edisi lama ISO 9001:2015 dan ISO 20457:2018 "
         "sudah ditarik (withdrawn) dan digantikan edisi 2026, sehingga kutipan pada dokumen ini "
         "memakai edisi terbaru.", B),
        ("2.1.6 Perancangan Antarmuka untuk Operator Produksi", dict(size=11, bold=True, space_after=4)),
        ("Antarmuka kiosk dirancang untuk dibaca dalam hitungan detik pada jarak berdiri dan "
         "pencahayaan lantai produksi. Prinsip yang dipakai adalah rasio data-ink tinggi dan "
         "penghindaran elemen dekoratif (Tufte, 2001), serta penyusunan tabel dan angka yang "
         "langsung dapat dibandingkan tanpa membaca ulang (Few, 2012). Konsekuensinya, layar utama "
         "hanya memuat umpan kamera, verdict, tiga angka agregat, dan waktu cacat terakhir, "
         "sementara rincian cacat dan rekomendasi dibuka melalui panel keterangan.", B),
    ])

    # 2.1.x sub-bagian — naikkan style ke Heading 3
    SUBHEADS = ["2.1.1", "2.1.2", "2.1.3", "2.1.4", "2.1.5", "2.1.6"]
    for _p in doc.paragraphs:
        _t = _p.text.strip()
        if any(_t.startswith(x) for x in SUBHEADS):
            _p.style = doc.styles["Heading 3"]

    # 2.2 Studi Terkait — paragraf "Terdapat empat kelompok..." tetap Normal
    j = find_heading("Studi Terkait", ii)
    replace_para_text(paras[j + 1],
        "Terdapat empat kelompok studi yang berkaitan langsung dengan sistem ini. Pertama, kajian "
        "inspeksi cacat injection molding berbasis pembelajaran mendalam, yaitu Ha dan Jeong (2021) "
        "yang membangun inspeksi CNN dengan edge computing dan IIoT, serta Bovo dkk. (2026) yang "
        "membandingkan beberapa konfigurasi setup inspeksi dan menyoroti kendala pencahayaan pada "
        "kondisi nyata. Kedua, kajian transfer learning untuk cacat spesifik, yaitu El Ghadoui dkk. "
        "(2024) dan Zhou dkk. (2023) yang melaporkan akurasi di kisaran 90-94% pada dataset "
        "terbatas. Ketiga, kajian representasi visual pra-latih, yaitu DINOv2 (Oquab dkk., 2024) "
        "yang menjadi tulang punggung ekstraksi fitur. Keempat, kajian arsitektur pengambilan "
        "pengetahuan, yaitu RAG (Lewis dkk., 2021) dan RRF (Cormack dkk., 2009) yang dipakai untuk "
        "menghasilkan rekomendasi berbasis dokumen.")
    p = paras[j + 1]
    p = chain(p, [
        ("Perbedaan sistem ini dengan studi di atas terletak pada tiga hal. Pertama, sistem ini tidak "
         "berhenti pada akurasi model, tetapi menerjemahkan keluaran model menjadi keputusan mutu "
         "yang dapat diaudit. Kedua, sistem menyertakan penjelasan berbasis aturan dan rujukan "
         "pengetahuan proses, bukan hanya label. Ketiga, sistem diuji pada dataset produksi nyata "
         "dua part dengan taksonomi lima kelas cacat yang disusun bersama tim, bukan pada dataset "
         "publik. Studi terdahulu umumnya melaporkan metrik model tanpa membahas bagaimana operator "
         "menerima dan memakai keputusan tersebut di lantai produksi.", B),
    ])

    # --- 2.3 Alternatif Solusi
    j = find_heading("Alternatif Solusi", ii)
    replace_para_text(paras[j + 1],
        "Tiga alternatif dipertimbangkan sebelum solusi ditetapkan.")
    p = paras[j + 1]
    p = chain(p, [
        ("Alternatif 1: deteksi objek dengan YOLO. Pendekatan ini menghasilkan lokasi cacat dan "
         "kecepatan inferensi tinggi, tetapi keputusan mutu tetap harus disusun manual di atas "
         "kotak pembatas, dan penjelasan kepada operator terbatas pada posisi kotak. Selain itu, "
         "anotasi bounding box per cacat jauh lebih mahal daripada anotasi tingkat gambar.", B),
        ("Alternatif 2: klasifikasi dengan pelatihan penuh dari nol. Pendekatan ini membutuhkan "
         "dataset berukuran besar dan waktu pelatihan lama, sehingga tidak realistis untuk data "
         "pabrik yang terbatas dan untuk tenggat Capstone.", B),
        ("Alternatif 3: klasifikasi berbasis fitur pra-latih (DINOv2) dengan kepala klasifikasi "
         "ringan, ditambah mesin aturan dan RAG untuk penjelasan. Pendekatan ini memanfaatkan "
         "representasi yang sudah kuat, sehingga pelatihan cukup ringan dan tetap dapat dijelaskan "
         "melalui aturan serta rujukan pengetahuan.", B),
    ])

    # --- 2.4 Solusi yang Dipilih
    j = find_heading("Solusi yang Dipilih", ii)
    replace_para_text(paras[j + 1],
        "Solusi yang dipilih adalah Alternatif 3. Alasannya: (a) kebutuhan utama pengguna adalah "
        "keputusan mutu yang konsisten dan dapat dipertanggungjawabkan, bukan koordinat cacat; (b) "
        "dataset tersedia berjumlah 2.234 citra yang tergolong kecil untuk pelatihan penuh, tetapi "
        "memadai untuk pelatihan ringan di atas fitur pra-latih; (c) mesin aturan memungkinkan setiap "
        "verdict ditelusuri ke aturan pemicunya; dan (d) RAG memungkinkan rekomendasi perbaikan "
        "berasal dari dokumen pengetahuan yang dapat diperiksa, bukan dari model bahasa yang bebas "
        "berhalusinasi. Konsekuensi yang diterima adalah tidak adanya lokalisasi piksel presisi; hal "
        "ini dinyatakan sebagai batasan pada Bab I dan diuji dampaknya pada Bab IV.")

    # =====================================================================
    # BAB III
    # =====================================================================
    iii = find_heading("BAB III")

    # --- 3.1 Tahapan Pengembangan
    j = find_heading("Tahapan Pengembangan Capstone", iii)
    replace_para_text(paras[j + 1],
        "Pengembangan dilakukan dalam lima tahap berurutan yang saling bergantung: (1) penyusunan "
        "dataset dan taksonomi cacat; (2) pengembangan model klasifikasi; (3) pembangunan lapisan "
        "keputusan dan basis pengetahuan; (4) pembangunan antarmuka kiosk dan integrasi; serta (5) "
        "pengujian dan evaluasi. Tahap 1 dan 2 dikerjakan oleh anggota tim yang berbeda sehingga "
        "berjalan paralel pada sebagian rentang waktu, sedangkan tahap 3 sampai 5 bergantung pada "
        "keluaran tahap sebelumnya. Diagram alur tahapan ditunjukkan pada Gambar 3.1.")
    set_image(img_para_after(j + 1),
              FIG / "gambar_3_1_tahapan_pengembangan.png", 15.5)

    # --- 3.2 Metode Pengembangan
    j = find_heading("Metode Pengembangan", iii)
    replace_para_text(paras[j + 1],
        "Metode pengembangan yang dipakai adalah iterative incremental dengan siklus pendek: setiap "
        "iterasi menghasilkan satu bagian sistem yang dapat dijalankan dan diuji, kemudian "
        "diperbaiki berdasarkan hasil uji. Metode ini dipilih karena ketergantungan antar-komponen "
        "tinggi (data, model, aturan, antarmuka) sehingga menunggu seluruh komponen selesai sebelum "
        "menguji berisiko besar. Siklus yang dijalankan sebanyak empat iterasi, yaitu: iterasi 1 "
        "kontrak data dan taksonomi; iterasi 2 model dan layanan inferensi; iterasi 3 mesin aturan "
        "dan RAG; iterasi 4 antarmuka kiosk dan pengujian integrasi. Tahapan metode ditunjukkan pada "
        "Gambar 3.2.")
    # gambar 3.2 ada setelah placeholder j+1; tangkap DULU sebelum chain menyisipkan paragraf
    img32 = img_para_after(j + 1)
    p = paras[j + 1]
    p = chain(p, [
        ("Setiap iterasi menetapkan kriteria selesai yang dapat diperiksa, misalnya pada iterasi 1 "
         "kelima kelas cacat dan satu kelas OK harus konsisten di seluruh berkas kontrak data; pada "
         "iterasi 3 setiap verdict harus dapat ditelusuri ke daftar aturan yang memicunya. Praktik "
         "ini mencegah pekerjaan dianggap selesai hanya karena kode sudah ditulis.", B),
    ])
    set_image(img32, FIG / "gambar_3_2_metode_pengembangan.png", 15.5)

    # --- 3.3 Data dan Sumber Data
    j = find_heading("Data dan Sumber Data", iii)
    replace_para_text(paras[j + 1],
        "Teknik pengumpulan data yang dipakai adalah analisis dokumen (document analysis), tanpa "
        "wawancara maupun kuesioner. Dua jenis dokumen yang dianalisis: (1) arsip citra produksi "
        "pabrik sebagai data primer, dan (2) artikel jurnal serta dokumentasi teknis sebagai data "
        "sekunder untuk landasan teori dan justifikasi metode pada Bab II. Data primer berupa citra "
        "produk hasil produksi nyata dari dua part, yaitu GRILLE ROOM VENT ASSY dan UPPR-CVR LWR-CVR. "
        "Total data 2.234 citra, terdiri atas 989 citra cacat (NG) dan 1.245 citra baik (OK). Citra "
        "cacat terbagi ke lima kelas: short shot 266 citra, flash 161 citra, silver streak 260 citra, "
        "filter media over 67 citra, dan minus collar 235 citra. Data tidak diambil dari dataset "
        "publik, melainkan dari arsip produksi, kemudian dianotasi manual pada tingkat gambar oleh "
        "anggota tim yang menangani data. Rincian komposisi per part dan per kelas disajikan pada "
        "Tabel 3.1.")
    p = paras[j + 1]
    # Tabel 3.1 disisipkan setelah paragraf ini (dibuat di build_tables)
    # gambar 3.3 ada setelah placeholder — tangkap dulu sebelum chain
    img33 = img_para_after(j + 1)
    set_image(img33, FIG / "gambar_3_3_penggunaan_data.png", 15.5)
    # caption 3.3 tepat setelah gambar; paragraf "Pembagian data" disisipkan SETELAH caption
    cap33 = img33._p.getnext()
    from docx.text.paragraph import Paragraph as _P
    cap33_p = _P(cap33, img33._parent)
    p = chain(cap33_p, [
        ("Pembagian data untuk pelatihan dan pengujian memakai rasio 80% latih, 10% validasi, dan "
         "10% uji dengan seed tetap agar hasil dapat direproduksi. Pembagian dilakukan pada tingkat "
         "gambar dan dijaga agar setiap kelas terwakili pada ketiga bagian. Seluruh citra melewati "
         "pemeriksaan awal untuk membuang berkas rusak dan citra yang tidak menampilkan produk "
         "secara utuh, karena kedua kondisi tersebut menurunkan mutu label.", B),
    ])

    # --- 3.4 Perangkat dan Teknologi
    j = find_heading("Perangkat dan Teknologi", iii)
    replace_para_text(paras[j + 1],
        "Perangkat keras pengembangan adalah satu komputer dengan prosesor tanpa GPU khusus, "
        "sehingga seluruh pelatihan dan inferensi dijalankan pada CPU. Perangkat lunak utama: Python "
        "sebagai bahasa, PyTorch untuk model DINOv2, FastAPI dan Uvicorn untuk layanan inferensi, "
        "serta HTML, CSS, dan JavaScript tanpa kerangka kerja untuk antarmuka kiosk. Pencarian "
        "hibrida memakai BM25 dan dense embedding, dengan model bahasa lokal untuk penyusunan "
        "rekomendasi. Penyimpanan data memakai berkas dan basis data ringan, sedangkan pengendalian "
        "versi memakai Git. Rincian versi dan pustaka tambahan dicatat pada berkas kebutuhan "
        "(requirements) di repositori agar dapat dipasang ulang.")

    # --- 3.5 Metode Pengujian
    j = find_heading("Metode Pengujian", iii)
    replace_para_text(paras[j + 1],
        "Pengujian dilakukan pada tiga tingkatan. Pertama, pengujian unit pada modul yang memiliki "
        "logika keputusan, terutama mesin aturan dan pencarian hibrida, menggunakan uji otomatis "
        "berbasis asersi. Kedua, pengujian fungsional pada layanan inferensi dan antarmuka, dengan "
        "skenario masukan citra cacat dan citra baik untuk memeriksa kebenaran verdict, kelengkapan "
        "panel keterangan, dan konsistensi angka agregat. Ketiga, pengujian model untuk mengukur "
        "akurasi, presisi, recall, dan F1 pada data uji, serta memeriksa perilaku model pada citra di "
        "luar data latih.")
    p = paras[j + 1]
    p = chain(p, [
        ("Indikator keberhasilan ditetapkan sebelum pengujian: (a) setiap verdict harus dapat "
         "ditelusuri ke minimal satu aturan pemicu; (b) angka total pada antarmuka harus sama dengan "
         "jumlah OK dan NG; (c) panel keterangan harus menampilkan kelas cacat, tingkat keparahan, "
         "dan tindakan operator; dan (d) metrik model dilaporkan apa adanya, termasuk bila hasilnya "
         "di bawah harapan. Poin (d) penting karena model yang gagal memuat checkpoint secara benar "
         "akan menghasilkan keluaran yang tampak wajar namun tidak bermakna; pengujian dirancang "
         "untuk menangkap kondisi tersebut.", B),
    ])

    print("Bab II-III ok")
    return dict(chain=chain, B=B)