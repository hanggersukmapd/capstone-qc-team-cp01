"""Rombak PROPOSAL_CAPSTONE individu jadi 4 bab sesuai Template Proposal Penelitian TI 2026.

Sumber: PROPOSAL_CAPSTONE_HanggerSukmaPrimaDarsono_41522010226_20261215.docx (5 bab)
Luaran: PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261215.docx (4 bab)

Pemetaan:
  BAB I  -> 1.1 Latar Belakang, 1.2 Perumusan Masalah, 1.3 Tujuan Penelitian,
            1.4 Batasan Masalah, 1.5 Sistematika Penulisan
  BAB II -> 2.1 Teori Utama, 2.2 Teori Pendukung, 2.3 Penelitian Terdahulu, 2.4 Gap Penelitian
  BAB III-> 3.1 Pendekatan, 3.2 Desain, 3.3 Subjek, 3.4 Instrumen,
            3.5 Tahapan Penelitian, 3.6 Teknik Pengumpulan Data, 3.7 Timeline
  BAB IV -> 4.1 Pencapaian Tujuan Penelitian, 4.2 Kontribusi Terhadap Bidang TI
  BAB V Kesimpulan Sementara dihapus (tidak ada di template proposal).
"""
import copy
from pathlib import Path

from docx import Document
from docx.text.paragraph import Paragraph

SRC = Path("proposals/guide_captsone/PROPOSAL_CAPSTONE_HanggerSukmaPrimaDarsono_41522010226_20261215.docx")
DST = Path("proposals/guide_captsone/PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261215.docx")


def main():
    doc = Document(str(SRC))
    paras = doc.paragraphs
    tables = doc.tables
    pel = [p._p for p in paras]
    tel = [t._tbl for t in tables]

    # elemen body berurutan (p dan tbl), sectPr dipisah
    order = []
    pi = ti = 0
    for ch in doc.element.body.iterchildren():
        tag = ch.tag.split("}")[1]
        if tag == "p":
            order.append(("p", pi))
            pi += 1
        elif tag == "tbl":
            order.append(("t", ti))
            ti += 1

    h2_proto = copy.deepcopy(pel[124])     # Heading 2
    body_proto = copy.deepcopy(pel[125])   # Normal justified
    body_ref = pel[125]

    def h2(text):
        el = copy.deepcopy(h2_proto)
        Paragraph(el, body_ref.getparent().getparent() and doc._body).text = ""
        par = Paragraph(el, doc._body)
        for r in par.runs[1:]:
            r._r.getparent().remove(r._r)
        if par.runs:
            par.runs[0].text = text
        else:
            par.add_run(text)
        return el

    def bp(text):
        el = copy.deepcopy(body_proto)
        par = Paragraph(el, doc._body)
        for r in par.runs[1:]:
            r._r.getparent().remove(r._r)
        if par.runs:
            par.runs[0].text = text
        else:
            par.add_run(text)
        return el

    def P(i):
        return pel[i]

    def T(i):
        return tel[i]

    # --- teks baru ---
    T_11b1 = ("Proses pembuatan kedua part berjalan pada satu lini injection molding. Bahan bijih plastik "
              "dilelehkan, diinjeksikan ke rongga cetakan, didinginkan, lalu part dikeluarkan dan diperiksa. "
              "Pada alur tersebut, cacat fisik seperti short shot, silver streak, minus collar, flash, dan "
              "filter media over muncul sebagai akibat parameter proses yang bergeser, bukan akibat kesalahan "
              "perakitan. Karena itu, keputusan menerima atau menolak produk harus diambil tepat setelah part "
              "keluar dari cetakan, sebelum produk masuk ke proses berikutnya.")
    T_11b2 = ("Secara sustainibilitas, keputusan mutu yang konsisten berpotensi menekan jumlah produk baik "
              "yang keliru ditolak (false reject) sehingga material dan energi yang sudah terpakai pada proses "
              "injeksi tidak terbuang percuma. Sebaliknya, produk cacat yang lolos akan menimbulkan biaya "
              "perbaikan dan klaim pelanggan yang lebih besar daripada biaya pemeriksaan itu sendiri.")

    T_BATAS_INTRO = "Batasan masalah pada penelitian ini yaitu:"

    T_SIS_INTRO = "Sistematika penulisan proposal penelitian ini disusun sebagai berikut:"
    SISTEMATIKA = [
        ("Pendahuluan", "Menguraikan latar belakang, perumusan masalah, tujuan penelitian, batasan masalah, "
                        "serta sistematika penulisan mengenai rancangan sistem inspeksi visual otomatis untuk "
                        "klasifikasi cacat produk plastik hasil injection molding."),
        ("Tinjauan Pustaka", "Menguraikan teori utama dan teori pendukung yang dipakai sistem, yaitu klasifikasi "
                             "citra berbasis deep learning, DINOv2 sebagai ekstraktor fitur, retrieval-augmented "
                             "generation, serta standar mutu ISO yang menjadi acuan penerimaan produk; dilanjutkan "
                             "dengan penelitian terdahulu dan gap penelitian."),
        ("Metode Penelitian", "Membahas pendekatan penelitian, desain penelitian, subjek penelitian, instrumen "
                              "penelitian, tahapan penelitian, teknik pengumpulan data, serta timeline penelitian."),
        ("Hasil yang Diharapkan", "Membahas pencapaian tujuan penelitian berupa rancangan produk dan rencana "
                                  "pengujiannya, serta kontribusi penelitian terhadap bidang Teknologi Informasi."),
        ("Daftar Pustaka", "Berisikan referensi yang menunjang penelitian ini."),
        ("Lampiran", "Berisikan lampiran pendukung, yaitu komposisi dataset dan prosedur pengolahan data."),
    ]

    T_31 = [
        ("Penelitian ini memakai pendekatan penelitian pengembangan (development research) dengan orientasi "
         "kuantitatif deskriptif. Pendekatan pengembangan dipilih karena luaran yang ditargetkan bukan penjelasan "
         "suatu fenomena, melainkan rancangan produk berupa antarmuka inspeksi mutu beserta pipeline pengolahan "
         "data, mesin aturan keputusan, dan dashboard rekapitulasi."),
        ("Orientasi kuantitatif dipakai pada bagian evaluasi, yaitu pengukuran akurasi, precision, recall, dan F1 "
         "untuk klasifikasi tingkat citra, serta pengukuran kegunaan antarmuka dengan instrumen baku. Data yang "
         "dianalisis berupa citra produksi dan dokumen mutu, bukan pendapat responden, sehingga tidak diperlukan "
         "uji statistik inferensial."),
        ("Sifat penelitian adalah deskriptif sampai tahap prototipe. Laporan ini menyajikan rancangan dan rencana "
         "pengujian; angka hasil pengujian dilaporkan pada Tugas Akhir setelah model dan basis pengetahuan "
         "terpasang utuh."),
    ]

    T_32 = ("Desain penelitian mengikuti siklus metode Prototype yang berulang dan berjalan searah jarum jam: "
            "komunikasi dengan pengguna untuk menetapkan kebutuhan, perancangan cepat, pembentukan prototipe, "
            "evaluasi oleh pengguna, lalu perbaikan. Satu iterasi dianggap selesai ketika kriteria selesai yang "
            "ditetapkan telah terpenuhi, misalnya kelima kelas cacat dan satu kelas OK konsisten dipakai di seluruh "
            "pipeline, basis data, dan antarmuka.")

    T_33 = ("Unit analisis adalah satu citra produk dengan satu label mutu. Dataset penelitian berjumlah 2.234 "
            "citra, terdiri atas 989 citra NG pada lima kelas cacat dan 1.245 citra OK. Sebaran per kelas adalah "
            "short shot 266 citra, silver streak 260 citra, minus collar 235 citra, flash 161 citra, dan filter "
            "media over 67 citra. Subjek yang diteliti bukan operator, melainkan citra produk beserta rekaman "
            "keputusan yang dihasilkan sistem.")

    T_35 = ("Kelima tahap tersebut menjadi kerangka penulisan proposal ini. Tahap penyusunan dataset dan taksonomi "
            "cacat serta pengembangan model klasifikasi diuraikan pada Bab III, sedangkan tahap perancangan mesin "
            "aturan, antarmuka, dan dashboard beserta rencana pengujiannya diuraikan pada Bab IV.")

    T_37 = [
        ("Penelitian dijadwalkan berjalan dari Desember 2026 sampai Juli 2027. Tahap pertama adalah penyusunan dan "
         "seminar proposal penelitian pada Desember 2026 sampai Januari 2027."),
        ("Tahap kedua adalah pengolahan dan validasi data, penyusunan mesin aturan keputusan, serta penyelesaian "
         "antarmuka inspeksi pada Februari sampai April 2027."),
        ("Tahap ketiga adalah pengujian kegunaan antarmuka dan pengujian konsistensi angka dashboard pada Mei 2027. "
         "Tahap keempat adalah penyusunan laporan dan seminar hasil Capstone Project pada Juni 2027, dilanjutkan "
         "penyempurnaan rancangan menjadi Tugas Akhir pada Juli 2027."),
        ("Rincian aktivitas beserta rentang waktunya disajikan pada Gantt chart di Subbab 4.1."),
    ]

    T_41 = ("Bab ini menguraikan hasil yang diharapkan dari penelitian, yaitu bentuk produk yang akan dihasilkan "
            "beserta cara capaiannya diperiksa terhadap tujuan pada Subbab 1.3. Uraian dibagi menjadi pencapaian "
            "tujuan penelitian dan kontribusi terhadap bidang Teknologi Informasi. Karena penelitian masih berada "
            "pada tahap rancangan, isi bab ini berupa rancangan produk dan rencana pengujian, bukan angka hasil "
            "pengujian.")

    T_42 = [
        ("Kontribusi teoretis penelitian ini adalah contoh penerapan klasifikasi citra tingkat gambar yang "
         "disandingkan dengan mesin aturan keputusan dan retrieval-augmented generation untuk menghasilkan keputusan "
         "mutu yang dapat dipertanggungjawabkan, bukan sekadar label kelas. Pendekatan ini mengisi celah antara "
         "keluaran probabilistik model dan keputusan terima-tolak yang benar-benar dipakai di lantai produksi."),
        ("Kontribusi praktisnya berupa kontrak data 2.234 citra dengan taksonomi lima kelas cacat ditambah satu "
         "kelas OK yang seragam di seluruh sistem, mesin aturan yang menerjemahkan kelas dan skor menjadi verdict "
         "ACCEPT, REVIEW, atau REJECT, serta antarmuka dan dashboard yang angkanya konsisten antara layar operator "
         "dan rekapitulasi supervisor. Kontrak data dan mesin aturan tersebut dapat dipakai ulang pada lini "
         "produksi lain dengan penyesuaian taksonomi cacat."),
    ]

    # --- susun ulang body ---
    seq = []
    # front matter 0..122 tidak berubah
    for k, i in order:
        if k == "p" and i == 123:
            break
        seq.append((k, i))

    seq += [("e", P(123))]
    # BAB I
    seq += [("e", P(124)), ("e", P(125)), ("e", P(126)), ("e", bp(T_11b1)), ("e", bp(T_11b2))]
    seq += [("e", P(127)), ("e", P(128)), ("e", P(129)), ("e", P(130)), ("e", P(131))]
    seq += [("e", P(132)), ("e", P(133)), ("e", P(134)), ("e", P(135)), ("e", P(136)), ("e", P(137))]
    # 1.4 Batasan Masalah
    seq += [("e", h2("1.4 Batasan Masalah")), ("e", bp(T_BATAS_INTRO))]
    for i in range(215, 223):
        seq.append(("e", P(i)))
    # 1.5 Sistematika Penulisan
    seq += [("e", h2("1.5 Sistematika Penulisan")), ("e", bp(T_SIS_INTRO))]
    for lead, desc in SISTEMATIKA:
        seq += [("e", bp(lead)), ("e", bp(desc))]

    # BAB II
    seq += [("e", P(151)), ("e", h2("2.1 Teori Utama"))]
    for i in (153, 155, 154, 158):
        seq.append(("e", P(i)))
    seq += [("e", h2("2.2 Teori Pendukung"))]
    for i in (157, 156, 159):
        seq.append(("e", P(i)))
    seq += [("e", h2("2.3 Penelitian Terdahulu"))]
    for i in (161, 163):
        seq.append(("e", P(i)))
    seq += [("e", T(3))]
    seq += [("e", h2("2.4 Gap Penelitian"))]
    for i in (162, 164, 165, 166):
        seq.append(("e", P(i)))

    # BAB III
    seq += [("e", P(167))]
    seq += [("e", h2("3.1 Pendekatan Penelitian"))]
    for t in T_31:
        seq.append(("e", bp(t)))
    seq += [("e", h2("3.2 Desain Penelitian")), ("e", bp(T_32))]
    for i in (182, 183, 184, 185):
        seq.append(("e", P(i)))
    seq += [("e", h2("3.3 Subjek Penelitian"))]
    for i in (146, 147):
        seq.append(("e", P(i)))
    seq += [("e", bp(T_33))]
    seq += [("e", h2("3.4 Instrumen Penelitian"))]
    for i in (173, 175):
        seq.append(("e", P(i)))
    seq += [("e", T(4))]
    for i in (176, 177, 178, 179, 180):
        seq.append(("e", P(i)))
    seq += [("e", T(5))]
    seq += [("e", h2("3.5 Tahapan Penelitian")), ("e", P(169)), ("e", bp(T_35)), ("e", P(170)), ("e", P(171))]
    seq += [("e", h2("3.6 Teknik Pengumpulan Data")), ("e", P(174))]
    seq += [("e", h2("3.7 Timeline Penelitian"))]
    for t in T_37:
        seq.append(("e", bp(t)))

    # BAB IV
    seq += [("e", P(186)), ("e", h2("4.1 Pencapaian Tujuan Penelitian")), ("e", bp(T_41))]
    for i in (149, 150, 189, 190, 191, 192, 194, 196, 197, 198, 199):
        seq.append(("e", P(i)))
    seq += [("e", P(202))]
    for i in range(203, 211):
        seq.append(("e", P(i)))
    for i in (225, 227, 229, 231):
        seq.append(("e", P(i)))
    for i in range(234, 240):
        seq.append(("e", P(i)))
    for i in (242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 253, 254, 255, 256, 257):
        seq.append(("e", P(i)))
    seq += [("e", T(6)), ("e", P(258)), ("e", P(259)), ("e", T(7))]

    seq += [("e", h2("4.2 Kontribusi Terhadap Bidang Teknologi Informasi")), ("e", P(139))]
    for t in T_42:
        seq.append(("e", bp(t)))

    # daftar pustaka + lampiran (265..akhir)
    for k, i in order:
        if k == "p" and i >= 265:
            seq.append((k, i))
        elif k == "t" and i >= 8:
            seq.append((k, i))

    # BAB V dihapus: 260..264 tidak dimasukkan

    body = doc.element.body
    sect = body.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}sectPr")
    for ch in list(body.iterchildren()):
        if ch is not sect:
            body.remove(ch)
    for k, i in seq:
        if k == "p":
            body.insert(list(body).index(sect) if sect is not None else len(body), pel[i])
        elif k == "t":
            body.insert(list(body).index(sect) if sect is not None else len(body), tel[i])
        else:
            body.insert(list(body).index(sect) if sect is not None else len(body), i)

    doc.save(str(DST))
    print("tersimpan:", DST, DST.stat().st_size, "byte")
    print("elemen:", len(seq))


if __name__ == "__main__":
    main()
