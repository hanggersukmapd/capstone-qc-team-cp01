import json, sys
from pathlib import Path

ROOT = Path(r"C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team")

H = lambda t, l=1: {"type": "heading", "text": t, "level": l}
P = lambda t: {"type": "paragraph", "text": t}
PB = lambda: {"type": "page_break"}
UL = lambda items: {"type": "bullet_list", "items": items}
OL = lambda items: {"type": "numbered_list", "items": items}
TBL = lambda header, rows: {"type": "table", "header": header, "rows": rows,
                            "style": "Light Grid Accent 1", "header_bold": True}

blocks = []

# ---------------------------------------------------------------- COVER
blocks += [
    H("PANDUAN PENJELASAN DEMO APLIKASI WEB QC INSPEKSI", 1),
    P("Pembagian per anggota tim: Wafiq, Rifan, Sukma"),
    P("Proyek Capstone — Sistem Inspeksi Visual Otomatis Berbasis DINOv2 dan "
      "Retrieval-Augmented Generation untuk Klasifikasi Cacat Produk Injection Molding"),
    P("Program Studi Teknik Informatika, Fakultas Ilmu Komputer, Universitas Mercu Buana"),
    P("Disusun: Desember 2026"),
    PB(),
]

# ---------------------------------------------------------------- RINGKASAN
blocks += [
    H("RINGKASAN EKSEKUTIF", 1),
    P("Dokumen ini menjawab satu pertanyaan: saat demo, apakah setiap anggota "
      "kelompok dapat menjelaskan bagiannya sendiri di dalam aplikasi web, tanpa "
      "saling memotong dan tanpa mengklaim hal yang bukan miliknya?"),
    P("Jawabannya bisa, dengan satu syarat. Setiap orang harus menguasai tiga hal: "
      "bagian mana yang ia bangun, bagaimana bagian itu tersambung ke bagian lain, "
      "dan di mana batas jujurnya. Ketiga hal itu dijabarkan penuh di dokumen ini "
      "untuk masing-masing anggota."),
    P("Aplikasi web terdiri atas tiga lapisan yang sengaja dipisahkan:"),
    UL([
        "Lapisan data dan taksonomi — milik Wafiq. Menentukan apa yang disebut cacat, "
        "ada berapa kelas, dan seberapa berat tiap kelas.",
        "Lapisan model — milik Rifan. Mengubah gambar produk menjadi daftar cacat "
        "berikut lokasi, keyakinan, dan luas area.",
        "Lapisan keputusan dan tampilan — milik Sukma. Mengubah daftar cacat menjadi "
        "keputusan lolos atau buang yang bisa dijelaskan, lalu menyajikannya di "
        "halaman web dan dashboard.",
    ]),
    P("Pemisahan ini bukan sekadar pembagian tugas. Pemisahan ini yang membuat "
      "keputusan buang atau lolos dapat diperiksa manusia, karena aturan keputusan "
      "ditulis terpisah dari model dan tidak tersembunyi di dalam bobot jaringan."),
    PB(),
]

# ---------------------------------------------------------------- SUSUNAN
blocks += [
    H("SUSUNAN DOKUMEN", 1),
    TBL(["Bagian", "Isi", "Untuk siapa"], [
        ["Bab 1", "Peta tanggung jawab dan aturan main saat demo", "Semua"],
        ["Bab 2", "Wafiq: dataset dan taksonomi cacat — penjelasan penuh", "Wafiq"],
        ["Bab 3", "Rifan: model computer vision — penjelasan penuh", "Rifan"],
        ["Bab 4", "Sukma: antarmuka, aturan keputusan, dashboard — penjelasan penuh", "Sukma"],
        ["Bab 5", "Susunan skrip demo per segmen waktu", "Semua"],
        ["Bab 6", "Daftar pertanyaan penguji dan penjawabnya", "Semua"],
        ["Bab 7", "Batas jujur dan klaim yang dilarang", "Semua"],
        ["Lampiran A", "Angka acuan yang harus dihafal", "Semua"],
        ["Lampiran B", "Daftar berkas penting di proyek", "Semua"],
    ]),
    PB(),
]

# ---------------------------------------------------------------- BAB 1
blocks += [
    H("BAB 1 — PETA TANGGUNG JAWAB DAN ATURAN MAIN", 1),

    H("1.1 Pembagian domain", 2),
    P("Tiga orang, tiga domain, tanpa tumpang tindih:"),
    TBL(["Anggota", "Domain", "Yang ia pegang di aplikasi web"], [
        ["Wafiq", "Dataset dan taksonomi", "Isi data yang membuat web punya arti: label, "
         "kelas, jumlah sampel, dan batas validitas data"],
        ["Rifan", "Model computer vision", "Bagian yang mengubah gambar menjadi daftar "
         "cacat: kelas, kotak, confidence, luas area"],
        ["Sukma", "Data pipeline, antarmuka, aturan keputusan, narasi", "Halaman web, "
         "aturan verdict, penyimpanan hasil, dashboard, ekspor, dokumen"],
    ]),

    H("1.2 Aturan main saat demo", 2),
    OL([
        "Setiap orang menjelaskan lapisannya, bukan menjelaskan aplikasi secara "
        "keseluruhan. Kalimat pembuka cukup satu: ini bagian saya, ini sambungannya.",
        "Jangan mengklaim angka akurasi model bila bukan bagian Anda. Angka akurasi "
        "belum ada yang boleh diklaim oleh siapa pun.",
        "Bila ditanya hal di luar bagian Anda, arahkan ke pemiliknya. Itu bukan "
        "kelemahan, itu tanda tim memahami batas.",
        "Satu hal yang tidak boleh dilewati siapa pun: menyebut bahwa demo memakai "
        "label asli dataset, bukan prediksi model. Ini disebut di awal, bukan menunggu "
        "ditanya.",
        "Bila tidak yakin sebuah angka, jawab akan dicek. Jangan mengarang.",
    ]),

    H("1.3 Susunan lapisan di layar", 2),
    P("Saat aplikasi terbuka di browser, yang terlihat adalah hasil tiga lapisan yang "
      "bekerja berurutan:"),
    OL([
        "Gambar masuk — dari kamera live atau dari berkas yang diunggah.",
        "Model mengubah gambar menjadi daftar kotak cacat beserta kelas, confidence, "
        "dan luas area. Di sini peran Rifan.",
        "Aturan keputusan mengubah daftar kotak menjadi verdict ACCEPT, REVIEW, atau "
        "REJECT beserta skor dan alasan tertulis. Di sini peran Sukma.",
        "Tampilan menampilkan hasil ke operator dan menyimpan riwayat. Di sini peran "
        "Sukma, dengan isi kelas dan severity yang berasal dari taksonomi Wafiq.",
    ]),
    P("Dua halaman yang tersedia: kiosk inspeksi di alamat akar dan dashboard di "
      "alamat /dashboard. Keduanya dilayani oleh satu proses server yang sama."),
    PB(),
]

# ---------------------------------------------------------------- BAB 2 WAFIQ
blocks += [
    H("BAB 2 — WAFIQ: DATASET DAN TAKSONOMI CACAT", 1),

    H("2.1 Peran dalam satu kalimat", 2),
    P("Wafiq menyediakan data dan bahasa kualitas: apa yang disebut cacat, bagaimana "
      "membedakan satu kelas cacat dari kelas lain, dan berapa banyak bukti yang "
      "tersedia untuk tiap kelas."),
    P("Peran ini bukan sekadar memindahkan berkas gambar. Tanpa taksonomi yang tegas, "
      "dua orang akan memberi label berbeda untuk gambar yang sama, dan model akan "
      "belajar kebingungan para pelabel, bukan cacat yang sebenarnya."),

    H("2.2 Yang dikerjakan, dengan angka", 2),
    UL([
        "Sumber data: arsip produksi injection molding manual, satu part sesuai scope "
        "revisi 17 Desember 2026, yaitu PART UPPR-CVR LWR-CVR.",
        "Total 920 citra, terdiri atas 555 citra NG dan 365 citra OK, dengan rasio "
        "NG terhadap OK sebesar 1,52 banding 1.",
        "Empat kelas cacat final ditambah satu kelas OK. Sebaran: minus_collar 235, "
        "flash 161, short_shot 92, filter_media_over 67, OK 365.",
        "Setiap kelas diberi kode, kategori, dan severity. Kode D1 sampai D4, kategori "
        "Dimensional, severity kritis atau mayor.",
        "Berkas sumber dipertahankan di lokasi aslinya dan tidak diubah. Proses "
        "pembersihan dan pembagian data memakai salinan, sehingga arsip asli tetap utuh "
        "sebagai bukti.",
        "Pembagian data menjadi train, validation, dan test dilakukan agar dapat "
        "diulang dengan hasil yang sama, lalu diserahkan ke Rifan untuk pelatihan.",
    ]),

    H("2.3 Tabel taksonomi yang harus bisa disebut", 2),
    TBL(["Kode", "Kelas", "Kategori", "Severity", "Jumlah", "Part asal"], [
        ["D1", "short_shot", "Dimensional", "kritis", "92", "UPPR-CVR 92"],
        ["D2", "flash", "Dimensional", "mayor", "161", "UPPR-CVR 161"],
        ["D3", "filter_media_over", "Dimensional", "mayor", "67", "UPPR-CVR 67"],
        ["D4", "minus_collar", "Dimensional", "kritis", "235", "UPPR-CVR 235"],
        ["—", "OK", "—", "none", "365", "UPPR-CVR 365"],
    ]),
    P("Pemeriksaan aritmetika yang harus bisa diucapkan tanpa melihat catatan: "
      "92 + 161 + 67 + 235 sama dengan 555. Lalu 555 + 365 sama dengan 920."),

    H("2.4 Bagian web yang harus ia jelaskan", 2),
    P("Wafiq tidak menjelaskan kode, tetapi menjelaskan asal-usul isi aplikasi. Empat "
      "titik sambung yang wajib dikuasai:"),
    OL([
        "Nama kelas yang muncul di aplikasi, yaitu short_shot, flash, filter_media_over, "
        "dan minus_collar, berasal dari taksonomi ini. Bukan nama karangan programmer.",
        "Kata severity kritis dan mayor yang muncul di modal keterangan juga "
        "berasal dari taksonomi ini. Kata kritis berarti cacat yang membuat part "
        "langsung ditolak.",
        "Angka pada panel jenis cacat di dashboard berakar pada sebaran dataset ini. "
        "Kelas dengan sampel paling sedikit adalah filter_media_over dengan 67 citra, "
        "sehingga performa kelas itu harus dilaporkan terpisah.",
        "Panel mode demo di halaman kiosk menampilkan tiga contoh gambar per kelas. "
        "Gambar-gambar itu adalah gambar asli dataset, diambil langsung dari folder "
        "berlabel, bukan gambar buatan.",
    ]),

    H("2.5 Kalimat siap pakai", 2),
    P("Kelas dan severity di aplikasi bukan karangan programmer. Itu hasil taksonomi "
      "dataset: 920 citra, 555 NG di empat kelas, 365 OK. Jadi ketika aplikasi "
      "menulis tolak karena cacat kritis, kata kritis itu sudah didefinisikan di data, "
      "bukan diputuskan di antarmuka."),

    H("2.6 Batas jujur yang wajib ia akui", 2),
    UL([
        "Label data bersifat per gambar, yaitu klasifikasi, bukan kotak pembatas. Karena "
        "itu tidak ada metrik lokalisasi seperti mAP atau IoU. Ini pula alasan kotak "
        "yang tergambar di layar demo bersifat indikatif, bukan hasil pengukuran model.",
        "Scope dipersempit ke satu part, sehingga kelas tidak lagi tercampur antar "
        "part. Part GRILLE ROOM VENT ASSY sebanyak 1.314 citra dan kelas silver_streak "
        "keluar dari dataset penelitian. Keduanya tetap ada di disk sebagai arsip, "
        "tidak diindeks.",
        "filter_media_over paling sedikit, hanya 67 citra. Recall kelas ini harus "
        "dilaporkan terpisah dan tidak boleh ditelan oleh akurasi global.",
        "Satu folder pada dataset, yaitu folder NG SILVER di part UPPR-CVR, kosong, "
        "nol berkas, sehingga kelas silver_streak keluar dari taksonomi. Ini disebut "
        "terbuka agar tidak dianggap data hilang.",
    ]),

    H("2.7 Pertanyaan yang ditujukan kepadanya", 2),
    TBL(["Pertanyaan", "Inti jawaban"], [
        ["Datanya dari mana?", "Arsip produksi injection molding manual, satu part "
         "PART UPPR-CVR LWR-CVR, dikumpulkan sebagai citra berlabel per folder kelas."],
        ["Kenapa hanya empat kelas, bukan dua belas?", "Taksonomi awal dua belas kelas "
         "disederhanakan menjadi empat kelas final ditambah OK, karena hanya kelas "
         "dengan bukti cukup yang dapat dilatih dan dievaluasi."],
        ["Bagaimana memastikan label konsisten?", "Taksonomi ditulis lebih dulu, "
         "lengkap dengan kategori dan severity, lalu dipakai sebagai acuan tunggal saat "
         "pelabelan. Kesepakatan antar pelabel diperiksa, bukan diasumsikan."],
        ["Kenapa data tidak seimbang?", "Itu kondisi nyata produksi. Kelas cacat jarang "
         "memang lebih sedikit daripada produk lolos. Kami tidak menyeimbangkan dengan "
         "data buatan karena akan mengubah arti angka evaluasi."],
        ["Ada berapa gambar untuk kelas tersepi?", "filter_media_over, 67 citra. Kami "
         "melaporkan performa kelas ini terpisah."],
        ["Apakah ada kotak pembatas di data?", "Tidak ada. Label per gambar. Ini batas "
         "yang kami akui, dan alasannya kotak di layar demo bersifat indikatif."],
        ["Bisa data ini dipakai model lain?", "Bisa. Pembagian data dibuat agar dapat "
         "diulang, dan taksonomi menjadi kontrak yang sama untuk semua pihak."],
    ]),
    PB(),
]

# ---------------------------------------------------------------- BAB 3 RIFAN
blocks += [
    H("BAB 3 — RIFAN: MODEL COMPUTER VISION", 1),

    H("3.1 Peran dalam satu kalimat", 2),
    P("Rifan membangun model yang mengubah gambar produk menjadi daftar cacat: kelas "
      "cacat apa, di mana lokasinya, seberapa yakin model, dan seluas apa areanya."),
    P("Model tidak memutuskan part lolos atau dibuang. Model hanya memberi bahan "
      "mentah untuk keputusan itu."),

    H("3.2 Yang dikerjakan", 2),
    UL([
        "Arsitektur: DINOv2 sebagai tulang punggung, dipadukan dengan dekoder "
        "segmentasi. Keluaran berupa peta kelas per piksel, bukan sekadar label "
        "per gambar.",
        "Pendekatan semi-supervised dengan sepuluh sampel berlabel per kelas. Tulang "
        "punggung DINOv2 sudah terlatih tanpa label dalam skala besar, sehingga "
        "penyesuaian hanya perlu sedikit contoh.",
        "Checkpoint aktif tersimpan sebagai berkas bobot di folder models dengan nama "
        "dinov2_semi_10shot_s42.",
        "Peta segmentasi diubah menjadi kotak melalui fungsi mask_to_boxes. Setiap "
        "komponen kelas cacat yang terhubung menjadi satu kotak, dengan luas di bawah "
        "0,05 persen diabaikan sebagai pecahan piksel nyasar.",
        "Setiap kotak membawa confidence yang dihitung sebagai rata-rata probabilitas "
        "piksel di dalam komponen tersebut, sehingga bukan angka karangan.",
        "Dua ukuran masukan: 224 piksel untuk jalur kamera realtime, dan 518 piksel "
        "untuk jalur unggah berkas yang mengejar akurasi.",
        "Menyediakan dua pintu inferensi yang dipakai server: satu menerima frame "
        "kamera dalam bentuk larik piksel, satu lagi menerima byte berkas unggahan.",
    ]),

    H("3.3 Alur teknis dari gambar sampai daftar kotak", 2),
    OL([
        "Gambar masuk, diubah urutan kanal warnanya, lalu diubah ukurannya menjadi 224 "
        "atau 518 piksel.",
        "Nilai piksel dinormalisasi memakai rata-rata dan simpangan baku yang sama "
        "dengan saat pelatihan.",
        "Gambar melewati model tanpa perhitungan gradien, menghasilkan nilai logit "
        "untuk setiap kelas.",
        "Fungsi softmax mengubah logit menjadi probabilitas, lalu diambil kelas dengan "
        "probabilitas tertinggi untuk setiap piksel. Hasilnya peta kelas.",
        "Peta kelas dipecah per kelas cacat, dan setiap komponen terhubung dihitung "
        "kotaknya beserta luas dan confidence.",
        "Kotak dinyatakan dalam koordinat relatif nol sampai satu, sehingga antarmuka "
        "dapat menggambarnya pada ukuran layar apa pun tanpa perlu tahu resolusi asli.",
    ]),

    H("3.4 Bagian web yang harus ia jelaskan", 2),
    OL([
        "Payload hasil model berisi daftar kotak, ringkasan jumlah dan luas total, "
        "verdict, serta lama inferensi. Bentuk payload ini sama untuk jalur kamera dan "
        "jalur unggah, sehingga antarmuka hanya punya satu cara membaca hasil.",
        "Model tidak menentukan lolos atau buang. Daftar kotak diserahkan kepada aturan "
        "keputusan. Pemisahan ini disengaja agar keputusan dapat diperiksa manusia.",
        "Pilihan 224 piksel untuk kamera dan 518 piksel untuk unggah adalah kompromi "
        "kecepatan terhadap akurasi, dan angka itu dapat diubah lewat variabel "
        "lingkungan tanpa menyentuh kode.",
        "Pada jalur kamera terdapat gerbang yang menghitung berapa persen area gambar "
        "berbeda dari warna latar. Bila di bawah dua persen, inferensi dilewati. Tujuan "
        "gerbang ini menghemat pemrosesan saat kamera tidak melihat part.",
    ]),

    H("3.5 Kalimat siap pakai", 2),
    P("Model saya menjawab empat pertanyaan: cacat apa, di mana, seberapa yakin, dan "
      "seluas apa. Model tidak menjawab part ini lolos atau dibuang. Pemisahan itu "
      "disengaja, supaya keputusan buang atau lolos bisa diperiksa manusia dan tidak "
      "tersembunyi di dalam bobot jaringan."),

    H("3.6 Batas jujur yang wajib ia akui", 2),
    P("Bagian ini paling rawan dan tidak boleh dihaluskan."),
    UL([
        "Checkpoint yang aktif saat ini dalam kondisi degenerate, yaitu model selalu "
        "memprediksi kelas latar belakang. Akibatnya tidak ada kotak yang terdeteksi dan "
        "semua part berakhir lolos. Kondisi ini terdokumentasi di dua dokumen audit di "
        "folder docs.",
        "Karena itu demo memakai mode label asli dataset, bukan prediksi model. Angka "
        "apa pun yang terlihat di layar demo tidak boleh disebut sebagai akurasi model.",
        "Checkpoint yang ada hanya mencakup tiga kelas cacat, yaitu short_shot, flash, "
        "dan minus_collar. Kelas filter_media_over belum ada di dalam "
        "bobot model. Ini keterbatasan nyata, bukan detail teknis kecil.",
        "Belum ada angka akurasi, presisi, recall, maupun mAP yang dapat diklaim. Yang "
        "tersedia adalah dokumen audit, bukan klaim hasil.",
        "Karena dataset tidak memiliki kotak pembatas, evaluasi lokalisasi belum dapat "
        "dilakukan sama sekali.",
        "Modul pencarian pengetahuan untuk penjelasan cacat sudah ada di dalam proyek, "
        "tetapi belum disambungkan ke aplikasi web. Jangan menyebut fitur itu aktif di "
        "demo.",
    ]),
    P("Cara menyampaikannya secara jujur dan tetap kuat: adapter dan alur inferensi "
      "sudah benar serta sudah diuji ujung ke ujung. Yang belum sehat adalah bobot "
      "checkpoint. Begitu checkpoint terlatih dipasang, jalur kode yang sama langsung "
      "memakai prediksi asli tanpa mengubah antarmuka."),

    H("3.7 Pertanyaan yang ditujukan kepadanya", 2),
    TBL(["Pertanyaan", "Inti jawaban"], [
        ["Modelnya apa?", "DINOv2 dengan dekoder segmentasi, empat kelas cacat ditambah "
         "latar belakang sesuai rancangan kontrak, dengan checkpoint aktif baru mencakup "
         "tiga kelas."],
        ["Kenapa segmentasi, bukan deteksi kotak biasa?", "Bentuk cacat tidak beraturan. "
         "Segmentasi memberi luas area yang lebih bermakna, lalu kotak diturunkan dari "
         "komponen yang terhubung."],
        ["Kenapa semi-supervised sepuluh sampel?", "Label mahal dan jumlahnya sedikit. "
         "Tulang punggung sudah terlatih tanpa label, sehingga penyesuaian cukup dengan "
         "sedikit contoh per kelas."],
        ["Berapa kecepatannya?", "Sekitar 0,8 detik per frame pada 224 piksel dengan "
         "empat thread CPU, dan sekitar 5,1 detik per frame pada 518 piksel. Ini bukan "
         "realtime tiga puluh frame per detik, dan kami tidak mengklaim begitu."],
        ["Kenapa dua ukuran masukan berbeda?", "Kamera mengejar kecepatan, unggah "
         "mengejar akurasi. Keduanya memakai jalur kode yang sama."],
        ["Bagaimana confidence dihitung?", "Rata-rata probabilitas softmax pada piksel "
         "di dalam komponen cacat, bukan angka yang ditetapkan manual."],
        ["Apa itu mode degenerate?", "Kondisi ketika model selalu memprediksi latar "
         "belakang untuk semua masukan. Kami mendeteksinya dengan menguji dua citra "
         "ekstrem, hitam pekat dan putih pekat. Bila keduanya latar belakang, berarti "
         "model buta."],
        ["Apakah model bisa dipakai sekarang?", "Alur dan adapter siap. Bobot belum "
         "sehat. Demo memakai label asli dataset dan itu kami sampaikan terbuka."],
        ["Bagaimana mengevaluasi kelas tersepi?", "Dengan melaporkan recall per kelas, "
         "bukan akurasi global. filter_media_over hanya 67 citra sehingga hasilnya harus "
         "dibaca hati-hati."],
    ]),
    PB(),
]

# ---------------------------------------------------------------- BAB 4 SUKMA
blocks += [
    H("BAB 4 — SUKMA: ANTARMUKA, ATURAN KEPUTUSAN, DASHBOARD", 1),

    H("4.1 Peran dalam satu kalimat", 2),
    P("Sukma membangun bagian yang dilihat dan dipakai orang: halaman web, aturan "
      "keputusan yang mengubah cacat menjadi verdict, penyimpanan riwayat, dashboard, "
      "ekspor, dan narasi dokumen."),
    P("Dialah yang menyambung ketiga lapisan, sehingga paling banyak menyentuh layar "
      "saat demo."),

    H("4.2 Yang dikerjakan", 2),
    OL([
        "Pipeline data: membersihkan folder, mendeteksi duplikat dan berkas rusak, "
        "membagi data menjadi train, validation, dan test, serta analisis data awal.",
        "Kontrak data bersama: satu berkas yang menjadi sumber tunggal untuk daftar "
        "kelas, kategori, severity, warna, ambang keputusan, dan fungsi keputusan. Semua "
        "pihak membaca dari berkas yang sama.",
        "Aplikasi web: satu server yang menyajikan halaman kiosk, halaman dashboard, "
        "layanan unggah berkas, dan kanal realtime untuk kamera.",
        "Penyimpanan: basis data SQLite dengan dua tabel, satu untuk riwayat deteksi dan "
        "satu untuk rincian cacat. Tanpa server basis data tambahan.",
        "Ekspor CSV dengan penanda BOM agar karakter Indonesia langsung benar saat "
        "dibuka di Excel Windows.",
        "Penanda kejujuran: mode label asli, mode data palsu, penanda sumber pada setiap "
        "payload, status kesehatan model pada endpoint health, dan panel peringatan "
        "model di antarmuka.",
        "Dokumen dan narasi: proposal, laporan, panduan demo, dan catatan keputusan.",
    ]),

    H("4.3 Aturan keputusan, bagian paling penting", 2),
    P("Inilah yang membuat aplikasi dapat dipertanggungjawabkan. Model memberi daftar "
      "kotak. Aturan keputusan mengubahnya menjadi tiga tingkat keputusan."),
    P("Rumus skor: skor sama dengan 100 dikurangi jumlah bobot severity dikali "
      "confidence untuk setiap cacat, lalu dikurangi penalti luas yang besarnya luas "
      "total dikali empat dan dibatasi maksimal 30. Skor akhir dibatasi nol sampai 100."),
    P("Bobot severity: kritis 12, mayor 6, minor 2, tidak ada 0, tidak dikenal 3."),
    P("Urutan aturan keputusan, dibaca dari atas:"),
    OL([
        "Bila ada cacat dengan severity kritis, keputusan REJECT dengan keterangan cacat "
        "kritis.",
        "Bila luas total cacat mencapai atau melewati 2 persen, keputusan REJECT dengan "
        "keterangan cacat luas, walaupun kelasnya minor.",
        "Bila ada cacat dengan severity mayor, keputusan REVIEW dengan keterangan cacat "
        "mayor.",
        "Bila hanya ada cacat minor dan luas di bawah ambang, keputusan ACCEPT dengan "
        "keterangan cacat minor.",
    ]),
    P("Batas atas skor per keputusan: REJECT paling tinggi 49, REVIEW paling tinggi 69, "
      "ACCEPT paling tinggi 89. Batas ini menjaga agar keputusan dan skor tidak saling "
      "bertentangan."),
    P("Setiap hasil membawa daftar alasan tertulis yang ditampilkan di modal keterangan. "
      "Inilah lapisan yang membuat keputusan dapat dijelaskan baris per baris, bukan "
      "kotak hitam."),

    H("4.4 Komposisi halaman kiosk", 2),
    P("Alamat akar menyajikan halaman operator. Susunan dari atas ke bawah:"),
    UL([
        "Header: nama part, badge status berjalan, tombol keterangan, dan tombol menuju "
        "dashboard.",
        "Panel kamera: video live, chip status yang menunjukkan mode kamera dan hasil "
        "terakhir, serta lapisan kotak cacat di atas video.",
        "Kartu statistik: total pemeriksaan, jumlah lolos, dan jumlah tidak lolos untuk "
        "sesi yang sedang berjalan.",
        "Kartu waktu NG terakhir: jam dan jenis cacat terakhir yang ditolak.",
        "Tombol kontrol: mulai, berhenti, atur ulang, dan unggah.",
        "Panel mode demo: hanya muncul saat mode label asli aktif. Berisi tombol per "
        "kelas cacat dan tiga contoh gambar asli per kelas.",
        "Footer: identitas lini, shift, status koneksi, dan jam berjalan.",
        "Modal keterangan: ringkasan verdict, part, waktu, confidence, jumlah cacat, "
        "serta tabel rincian berisi nama cacat, kategori, severity, luas, confidence, dan "
        "aksi operator.",
    ]),

    H("4.5 Dua jalur pemeriksaan", 2),
    P("Jalur pertama, kamera live melalui kanal realtime:"),
    OL([
        "Operator menekan mulai. Peramban meminta izin kamera lalu membuka kanal "
        "realtime ke server.",
        "Frame diambil kira-kira setiap 300 milidetik, dikodekan, dan dikirim ke server.",
        "Server memeriksa lebih dulu apakah ada part di depan kamera. Bila area part di "
        "bawah dua persen, inferensi dilewati dan server membalas bahwa tidak ada part.",
        "Bila ada part, model dijalankan, aturan keputusan diterapkan, hasil disimpan, "
        "lalu dikirim balik.",
        "Antarmuka menggambar kotak dan memperbarui statistik. Nomor urut frame dipakai "
        "agar hasil yang terlambat dapat dibuang.",
    ]),
    P("Jalur kedua, unggah berkas melalui layanan REST:"),
    OL([
        "Operator menekan unggah dan memilih berkas gambar.",
        "Peramban mengirim berkas ke layanan deteksi.",
        "Server membaca berkas, menjalankan model pada 518 piksel, menerapkan aturan "
        "keputusan, menyimpan hasil, lalu mengembalikan payload yang bentuknya sama "
        "dengan jalur kamera.",
    ]),

    H("4.6 Dashboard", 2),
    UL([
        "Filter waktu: hari ini, tujuh hari, tiga puluh hari, sembilan puluh hari.",
        "Filter sumber data: semua, hanya demo, atau hanya model asli. Filter ini yang "
        "membuktikan data demo dan data model tidak pernah tercampur.",
        "Kartu ringkasan angka kunci, tabel riwayat inspeksi terbaru berisi waktu, "
        "verdict, skor, jumlah cacat, dan sumber data.",
        "Panel jenis cacat, serta tombol ekspor CSV dan tombol kembali ke kiosk.",
    ]),

    H("4.7 Cara menjalankan saat demo", 2),
    OL([
        "Klik dua kali berkas DEMO.bat di folder proyek.",
        "Server berjalan di latar belakang tanpa jendela terminal.",
        "Skrip menunggu sampai server menjawab pemeriksaan kesehatan, lalu membuka "
        "peramban secara otomatis ke alamat aplikasi.",
        "Tunggu sepuluh sampai tiga puluh detik karena model perlu waktu dimuat.",
        "Untuk mematikan, klik dua kali berkas STOP_DEMO.bat.",
    ]),
    P("Berkas DEMO.bat menyalakan mode label asli dataset. Ini bukan detail teknis, ini "
      "hal yang wajib disebut saat demo."),

    H("4.8 Kalimat siap pakai", 2),
    P("Model memberi bahan mentah berupa kotak, confidence, dan luas. Keputusan lolos "
      "atau buang dihitung oleh aturan tertulis yang sama persis untuk semua jalur, dan "
      "alasannya ditampilkan kepada operator di modal keterangan. Dashboard lalu "
      "merekap hasilnya, dengan filter supaya data demo dan data model tidak pernah "
      "tercampur."),

    H("4.9 Batas jujur yang wajib ia akui", 2),
    UL([
        "Belum ada autentikasi atau login, dan pengaturan izin lintas asal masih "
        "terbuka. Aplikasi dirancang untuk jaringan lokal satu pabrik, bukan untuk "
        "internet publik.",
        "Kemampuan realtime di prosesor sekitar 0,8 detik per frame, bukan tiga puluh "
        "frame per detik. Gerbang ada part dipakai supaya pemrosesan tidak terbuang saat "
        "kamera kosong.",
        "Demo hari ini memperlihatkan sistemnya, bukan akurasi modelnya.",
        "Modul penjelasan berbasis pencarian pengetahuan sudah ada di dalam proyek, "
        "tetapi belum disambungkan ke aplikasi web.",
    ]),

    H("4.10 Pertanyaan yang ditujukan kepadanya", 2),
    TBL(["Pertanyaan", "Inti jawaban"], [
        ["Sistemnya apa?", "Satu proses server yang menyajikan antarmuka, melayani "
         "unggah berkas, membuka kanal realtime untuk kamera, dan menjalankan model di "
         "proses yang sama."],
        ["Kenapa satu server, bukan dua layanan terpisah?", "Satu penerapan, satu porta, "
         "satu titik kegagalan yang mudah dijelaskan. Antarmuka tidak tahu soal model, "
         "sehingga penggantian model tidak menyentuh tampilan."],
        ["Kenapa kamera memakai kanal realtime?", "Kamera mengirim frame terus-menerus. "
         "Satu koneksi dua arah lebih hemat daripada permintaan berulang."],
        ["Kenapa tidak memakai kerangka kerja antarmuka?", "Antarmuka ditulis dengan "
         "HTML, CSS, dan JavaScript biasa tanpa langkah build. Ringan, jalan luring, dan "
         "mudah diaudit."],
        ["Dari mana keputusan lolos atau buang?", "Dari aturan tertulis, bukan dari "
         "model. Rumus skor dan urutan aturannya dapat ditunjukkan."],
        ["Kenapa tiga tingkat keputusan, bukan dua?", "Ada cacat minor yang masih layak "
         "lolos tetapi perlu dilihat manusia. Tingkat REVIEW memisahkan kondisi itu dari "
         "penolakan."],
        ["Bisa dijelaskan ke penguji?", "Bisa. Setiap hasil membawa daftar alasan "
         "tertulis yang tampil di modal keterangan."],
        ["Hasilnya disimpan di mana?", "Basis data SQLite di dalam folder aplikasi, dua "
         "tabel, tanpa server basis data tambahan."],
        ["Data hilang bila server dimatikan?", "Tidak. Riwayat tersimpan di berkas basis "
         "data dan tetap ada setelah server dinyalakan lagi."],
        ["Bisa diekspor?", "Bisa, berupa CSV dengan penanda BOM agar langsung benar di "
         "Excel Windows."],
        ["Kenapa tidak dijadikan berkas EXE?", "Secara teknis bisa, tetapi pustaka model "
         "membuat paket berukuran sangat besar dan rawan gagal memuat pustaka di mesin "
         "lain. Untuk demo satu laptop, skrip lebih andal."],
        ["Bisa diakses dari perangkat lain?", "Bisa dalam satu jaringan lokal karena "
         "server mendengarkan pada semua antarmuka. Tanpa login, jadi hanya untuk "
         "jaringan internal."],
    ]),
    PB(),
]

# ---------------------------------------------------------------- BAB 5 SKRIP
blocks += [
    H("BAB 5 — SUSUNAN SKRIP DEMO PER SEGMEN", 1),
    P("Total sekitar delapan menit. Setiap segmen punya satu pembicara utama. Pembicara "
      "lain hanya menyambung bila ditanya."),
    TBL(["Waktu", "Pembicara", "Yang dibuka", "Poin kunci"], [
        ["0:00 - 1:00", "Sukma", "Halaman kiosk",
         "Apa yang dilihat: dua halaman, tiga lapisan, dan siapa memegang lapisan mana"],
        ["1:00 - 2:30", "Wafiq", "Panel mode demo",
         "Asal data: 920 citra, 555 NG dan 365 OK, empat kelas, arti severity"],
        ["2:30 - 4:00", "Rifan", "Panel mode demo, pilih kelas NG",
         "Model: DINOv2 segmentasi, peta kelas menjadi kotak, confidence, 224 lawan 518 "
         "piksel"],
        ["4:00 - 5:30", "Sukma", "Modal keterangan",
         "Aturan skor, daftar alasan, mengapa REJECT atau REVIEW atau ACCEPT"],
        ["5:30 - 6:30", "Sukma dan Rifan", "Tombol unggah",
         "Jalur kedua: layanan REST, bentuk payload sama, jalur kode sama"],
        ["6:30 - 7:30", "Sukma", "Halaman dashboard",
         "Filter sumber demo lawan model asli, kartu ringkasan, ekspor CSV"],
        ["7:30 - 8:00", "Semua", "—", "Satu kalimat penutup bersama"],
    ]),
    P("Bila waktu mepet, lewati segmen unggah dan ekspor CSV. Jangan lewati modal "
      "keterangan, karena di situlah bukti bahwa keputusan dapat dijelaskan. Jangan "
      "lewati penyebutan bahwa demo memakai label asli dataset."),

    H("5.1 Urutan langkah yang disarankan", 2),
    OL([
        "Buka halaman kiosk. Sebut nama part dan badge status berjalan.",
        "Sebutkan lebih dulu bahwa demo memakai label asli dataset, bukan prediksi "
        "model. Jangan menunggu ditanya.",
        "Pilih kelas OK di panel mode demo. Tunjukkan hasil lolos dengan skor penuh.",
        "Pilih kelas kritis, misalnya short_shot atau minus_collar. Tunjukkan hasil "
        "ditolak.",
        "Buka modal keterangan. Tunjukkan skor, aturan yang terpicu, dan tabel rincian.",
        "Tutup modal. Tekan unggah, unggah satu gambar, tunjukkan jalur kedua.",
        "Buka dashboard di tab baru. Ubah filter sumber ke hanya demo, lalu ke hanya "
        "model asli, tunjukkan datanya terpisah.",
        "Tekan ekspor CSV bila waktu memungkinkan.",
    ]),

    H("5.2 Kalimat penutup bersama", 2),
    P("Aplikasi sudah lengkap dari ujung ke ujung: data berlabel, model, aturan "
      "keputusan yang dapat dijelaskan, dashboard, dan ekspor. Bagian yang belum adalah "
      "akurasi model, dan demo hari ini memakai label asli dataset. Itu kami sampaikan "
      "terbuka, bukan disembunyikan."),
    PB(),
]

# ---------------------------------------------------------------- BAB 6 Q&A
blocks += [
    H("BAB 6 — DAFTAR PERTANYAAN PENGUJI DAN PENJAWABNYA", 1),

    H("6.1 Tiga pertanyaan jebakan", 2),
    TBL(["Pertanyaan", "Penjawab", "Inti jawaban"], [
        ["Ini prediksi model atau label asli?", "Rifan dan Sukma",
         "Label asli dataset. Mode label asli aktif, penanda sumber pada payload "
         "menyebut ground truth. Checkpoint masih degenerate dan itu terdokumentasi di "
         "dokumen audit."],
        ["Mengapa part ini ditolak?", "Sukma",
         "Tunjukkan daftar alasan di modal: severity kritis, atau luas mencapai dua "
         "persen, atau ada cacat mayor. Skor dihitung dari bobot tertulis."],
        ["Berapa akurasi modelnya?", "Rifan",
         "Belum dapat diklaim karena checkpoint belum sehat. Yang ada dokumen audit, "
         "bukan klaim angka."],
    ]),

    H("6.2 Bila pertanyaan di luar tiga itu", 2),
    P("Jawab bahwa akan dicek dan disampaikan kemudian. Jangan mengarang angka. Satu "
      "angka karangan merusak seluruh kredibilitas demo, sedangkan satu jawaban akan "
      "dicek justru menunjukkan kejujuran."),

    H("6.3 Pembagian penjawab berdasarkan domain", 2),
    TBL(["Topik pertanyaan", "Diarahkan ke"], [
        ["Asal data, jumlah sampel, definisi kelas, konsistensi label", "Wafiq"],
        ["Arsitektur model, pelatihan, kecepatan inferensi, confidence, kondisi checkpoint",
         "Rifan"],
        ["Alur aplikasi, aturan keputusan, skor, penyimpanan, dashboard, ekspor, cara "
         "menjalankan", "Sukma"],
        ["Rencana perbaikan dan langkah berikutnya", "Semua, dipimpin Sukma"],
    ]),
    PB(),
]

# ---------------------------------------------------------------- BAB 7 BATAS
blocks += [
    H("BAB 7 — BATAS JUJUR DAN KLAIM YANG DILARANG", 1),
    P("Bagian ini dibuat supaya tim tidak terjebak mengklaim hal yang tidak dapat "
      "dibuktikan. Semua butir di bawah sudah diketahui penguji bila mereka membaca "
      "dokumen audit, jadi lebih baik disebut sendiri."),

    H("7.1 Yang tidak boleh diklaim", 2),
    UL([
        "Jangan menyebut angka akurasi, presisi, recall, atau mAP apa pun. Belum ada "
        "yang sah untuk diklaim.",
        "Jangan menyebut hasil di layar demo sebagai prediksi model. Itu label asli "
        "dataset.",
        "Jangan menyebut model sudah mendeteksi empat kelas. Checkpoint yang ada baru "
        "mencakup tiga kelas.",
        "Jangan menyebut aplikasi sudah memiliki penjelasan berbasis pencarian "
        "pengetahuan. Modulnya ada di proyek, tetapi belum disambungkan ke aplikasi web.",
        "Jangan menyebut sistem siap produksi. Belum ada autentikasi dan belum diuji di "
        "lantai produksi.",
        "Jangan menyebut performa realtime tiga puluh frame per detik. Angka sebenarnya "
        "sekitar 0,8 detik per frame pada 224 piksel.",
        "Jangan menyebut kotak di layar demo sebagai hasil pengukuran lokasi cacat. "
        "Dataset tidak memiliki kotak pembatas, sehingga kotak itu indikatif.",
    ]),

    H("7.2 Yang justru memperkuat posisi tim bila disebut", 2),
    UL([
        "Aplikasi memisahkan model dari aturan keputusan, sehingga keputusan dapat "
        "diperiksa manusia.",
        "Setiap hasil membawa daftar alasan tertulis yang tampil ke operator.",
        "Data demo dan data model dipisahkan dengan penanda sumber, dan dashboard punya "
        "filter untuk membuktikannya.",
        "Kondisi model yang belum sehat dideteksi otomatis oleh sistem, bukan "
        "disembunyikan. Endpoint kesehatan melaporkan status degenerate, bukan mengaku "
        "siap.",
        "Seluruh alur sudah berjalan ujung ke ujung. Yang tertunda adalah bobot model, "
        "bukan sistemnya.",
    ]),
    PB(),
]

# ---------------------------------------------------------------- LAMPIRAN A
blocks += [
    H("LAMPIRAN A — ANGKA ACUAN YANG HARUS DIHAFAL", 1),
    TBL(["Butir", "Nilai"], [
        ["Total citra", "920"],
        ["Citra NG", "555"],
        ["Citra OK", "365"],
        ["Rasio NG terhadap OK", "1,52 : 1"],
        ["Jumlah kelas cacat", "4, ditambah 1 kelas OK"],
        ["Jumlah part", "1, yaitu PART UPPR-CVR LWR-CVR"],
        ["short_shot", "92 citra, kritis, Dimensional"],
        ["flash", "161 citra, mayor, Dimensional"],
        ["filter_media_over", "67 citra, mayor, Dimensional"],
        ["minus_collar", "235 citra, kritis, Dimensional"],
        ["Bobot severity kritis, mayor, minor, tidak dikenal", "12, 6, 2, 3"],
        ["Ambang luas untuk REJECT", "2 persen"],
        ["Faktor penalti luas", "4, dibatasi maksimal 30"],
        ["Batas skor REJECT, REVIEW, ACCEPT", "49, 69, 89"],
        ["Ukuran masukan kamera", "224 piksel"],
        ["Ukuran masukan unggah", "518 piksel"],
        ["Waktu inferensi kamera", "sekitar 0,8 detik per frame, empat thread CPU"],
        ["Waktu inferensi unggah", "sekitar 5,1 detik per frame"],
        ["Ambang gerbang ada part", "2 persen area"],
        ["Ambang luas minimum kotak", "0,05 persen"],
        ["Interval kirim frame kamera", "sekitar 300 milidetik"],
        ["Kelas di dalam checkpoint aktif", "3, yaitu short_shot, flash, minus_collar"],
        ["Porta aplikasi saat demo", "8012"],
    ]),
    PB(),
]

# ---------------------------------------------------------------- LAMPIRAN B
blocks += [
    H("LAMPIRAN B — BERKAS PENTING DI PROYEK", 1),
    TBL(["Berkas atau folder", "Isi"], [
        ["app/server.py", "Server aplikasi: antarmuka, layanan unggah, kanal realtime, "
         "dashboard, ekspor"],
        ["app/frontend/", "Halaman kiosk, halaman dashboard, gaya tampilan, logika "
         "antarmuka, kontrak label"],
        ["app/model/predictor.py", "Pintu tunggal inferensi: dari frame kamera atau byte "
         "berkas menjadi payload hasil"],
        ["app/store.py", "Penyimpanan riwayat ke basis data SQLite dan agregat untuk "
         "dashboard"],
        ["app/gt_index.py", "Indeks label asli dataset untuk mode demo replay"],
        ["src/shared/constants.py", "Kontrak data bersama: daftar kelas, severity, "
         "ambang, dan fungsi keputusan"],
        ["src/ml/dinov2_seg.py", "Definisi arsitektur model"],
        ["src/ml/infer.py", "Fungsi pengubah peta segmentasi menjadi kotak"],
        ["src/rag/", "Modul pencarian pengetahuan, sudah ada tetapi belum disambungkan "
         "ke aplikasi web"],
        ["data/knowledge/", "Berkas markdown pengetahuan cacat"],
        ["docs/FAKTA_PROJECT.md", "Sumber angka tunggal untuk semua dokumen"],
        ["docs/PANDUAN_DEMO_APLIKASI_WEB.md", "Panduan teknis lengkap aplikasi web"],
        ["docs/PEMBAGIAN_PENJELASAN_DEMO_PER_ANGGOTA.md", "Versi ringkas pembagian "
         "penjelasan per anggota"],
        ["docs/audit_dinov2_semi_10shot.md", "Audit kondisi checkpoint DINOv2"],
        ["docs/audit_unet_scratch_10shot.md", "Audit checkpoint pembanding"],
        ["DEMO.bat", "Menyalakan server tanpa jendela terminal lalu membuka peramban"],
        ["STOP_DEMO.bat", "Mematikan server demo"],
        ["proposals/", "Dokumen proposal dan templat kampus"],
    ]),
]

spec = {
    "page": {"width_mm": 210, "height_mm": 297,
             "margins_mm": {"top": 22, "bottom": 22, "left": 22, "right": 20}},
    "footer_page_numbers": True,
    "styles": [
        {"name": "Isi", "base": "Normal", "font": "Calibri", "size_pt": 10.5},
    ],
    "blocks": blocks,
}

out = ROOT / "docs" / "spec_panduan_demo.json"
out.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", out, len(blocks), "blocks")
