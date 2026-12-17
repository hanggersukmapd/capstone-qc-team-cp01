# -*- coding: utf-8 -*-
"""
Sempitkan scope proposal rev3 -> rev4: 1 part (UPPR-CVR LWR-CVR), 4 kelas cacat.

Perubahan:
  - GRILLE ROOM VENT ASSY dikeluarkan dari dataset penelitian (tetap ada di disk).
  - silver_streak dikeluarkan dari taksonomi.
  - Total 2.234 -> 920 ; NG 989 -> 555 ; OK 1.245 -> 365
  - Split 1.787/224/223 -> 736/92/92
  - Kode kelas dirapatkan D1-D4.
"""
import shutil
from pathlib import Path

import docx

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "proposals/guide_captsone/PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261216_rev3.docx"
DST = SRC.with_name("PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261217_rev4.docx")

# ---------- helper: ganti teks paragraf tanpa merusak run ----------
def set_par_text(par, text):
    """Tulis ulang teks paragraf; simpan format run pertama."""
    if not par.runs:
        par.add_run(text)
        return
    par.runs[0].text = text
    for r in par.runs[1:]:
        r.text = ""

def sub_par(par, old, new):
    """Ganti substring pada paragraf (aman untuk multi-run)."""
    if old not in par.text:
        return False
    full = par.text.replace(old, new)
    set_par_text(par, full)
    return True

def sub_cell(cell, old, new):
    if old not in cell.text:
        return False
    tgt = None
    for p in cell.paragraphs:
        if old in p.text:
            tgt = p
            break
    if tgt is None:
        return False
    return sub_par(tgt, old, new)

shutil.copy2(SRC, DST)
d = docx.Document(str(DST))
ps = d.paragraphs

# ============================================================
# 1. BATASAN (Bab I) — P131..P134
# ============================================================
set_par_text(ps[131],
    "2. Data penelitian berjumlah 920 citra dari satu part, yaitu UPPR-CVR LWR-CVR, "
    "dengan 555 citra NG dan 365 citra OK.")

set_par_text(ps[132],
    "3. Sebaran kelas timpang: minus collar 235 citra dan flash 161 citra mendominasi, "
    "sedangkan filter media over hanya 67 citra, sehingga recall kelas tersepi dilaporkan terpisah.")

set_par_text(ps[133],
    "4. Kelas tersepi adalah filter media over dengan 67 citra (12% dari NG).")

set_par_text(ps[134],
    "5. Cacat silver streak tidak dipakai: seluruh citranya hanya berasal dari part GRILLE ROOM VENT ASSY "
    "yang berada di luar ruang lingkup, dan folder NG - SILVER pada part UPPR-CVR LWR-CVR kosong (0 berkas).")

# ============================================================
# 2. RUMUSAN MASALAH — P120
# ============================================================
sub_par(ps[120], "2.234 citra produksi nyata", "920 citra produksi nyata")
sub_par(ps[120], "lima kelas cacat", "empat kelas cacat")

# ============================================================
# 3. KERANGKA PEMIKIRAN — P167
# ============================================================
sub_par(ps[167], "2.234 citra produksi", "920 citra produksi")
sub_par(ps[167], "taksonomi lima kelas cacat", "taksonomi empat kelas cacat")

# ============================================================
# 4. METODE — P176, P177
# ============================================================
sub_par(ps[176], "kelima kelas cacat", "keempat kelas cacat")
sub_par(ps[177], "kelima kelas cacat", "keempat kelas cacat")

# ============================================================
# 5. SUBJEK & OBJEK — P181, P183
# ============================================================
set_par_text(ps[181],
    "Produk yang diperiksa adalah satu part plastik hasil injeksi dari satu lini produksi, yaitu "
    "UPPR-CVR LWR-CVR, yang berfungsi sebagai penutup dan penyangga ventilasi pada unit pendingin ruangan. "
    "Part ini merupakan part fungsional berdinding tipis dengan rusuk penguat, sehingga pengisian rongga "
    "cetakan harus merata agar tidak timbul kekurangan material maupun garis aliran. Cacat yang diperiksa "
    "berjumlah empat kelas, yaitu short shot dan minus collar yang bersifat dimensional dan berkategori "
    "kritis, serta flash dan filter media over yang berkategori mayor.")

set_par_text(ps[183],
    "Unit analisis adalah satu citra produk dengan satu label mutu. Dataset penelitian berjumlah 920 citra, "
    "terdiri atas 555 citra NG pada empat kelas cacat dan 365 citra OK. Sebaran per kelas adalah minus collar "
    "235 citra, flash 161 citra, short shot 92 citra, dan filter media over 67 citra. Subjek yang diteliti "
    "bukan operator, melainkan citra produk beserta rekaman keputusan yang dihasilkan sistem.")

# ============================================================
# 6. TEKNIK PENGUMPULAN DATA — P198
# ============================================================
set_par_text(ps[198],
    "Analisis dokumen (document analysis) menjadi satu-satunya teknik pengumpulan data di sini; wawancara "
    "dan kuesioner tidak dipakai. Arsip citra produksi pabrik berperan sebagai data primer, sementara artikel "
    "jurnal dan dokumentasi teknis menjadi data sekunder yang menopang landasan teori serta justifikasi metode "
    "pada Bab II. Data primernya berupa citra produk dari produksi nyata satu part, yaitu UPPR-CVR LWR-CVR. "
    "Dari part itu terkumpul 920 citra, dengan rincian 555 citra cacat (NG) dan 365 citra baik (OK). Empat kelas "
    "cacat yang menyusun kelompok NG adalah minus collar (235 citra), flash (161 citra), short shot (92 citra), "
    "dan filter media over (67 citra). Asalnya arsip produksi, bukan dataset publik. Anotasi tingkat gambar "
    "dikerjakan manual oleh anggota tim yang menangani data. Komposisi per kelas dirinci pada Tabel 3.1, "
    "sementara alur pemakaian data, dari arsip citra sampai subset latih, validasi, dan uji, digambarkan "
    "pada Gambar 3.2.")

# ============================================================
# 7. KELEBIHAN RANCANGAN — P166, P209, P236
# ============================================================
sub_par(ps[166], "dari dua part dengan taksonomi lima kelas cacat", "dari satu part dengan taksonomi empat kelas cacat")
sub_par(ps[236], "2.234 citra yang tersedia", "920 citra yang tersedia")
set_par_text(ps[209],
    "Inspeksi mutu sebelum sistem ini dikembangkan dikerjakan secara visual oleh operator. Setiap produk yang "
    "keluar dari mesin injection molding diperiksa dengan mata telanjang untuk mendeteksi short shot, flash, "
    "filter media over, dan minus collar. Operator lalu memutuskan apakah produk diterima, diperiksa ulang, "
    "atau ditolak. Keputusan itu tidak tercatat secara terstruktur dan amat bergantung pada pengalaman serta "
    "kondisi operator. Akibatnya, perbandingan antar-shift dan audit menjadi sulit dilakukan. Pada saat "
    "keputusan diambil, belum ada mekanisme yang menghubungkan temuan cacat dengan pengetahuan proses, yakni "
    "penyebab dan tindakan perbaikan. Gambar 4.1 menggambarkan proses berjalan tersebut.")

# ============================================================
# 8. KONTRIBUSI — P256
# ============================================================
sub_par(ps[256], "kontrak data 2.234 citra dengan taksonomi lima kelas cacat",
        "kontrak data 920 citra dengan taksonomi empat kelas cacat")

# ============================================================
# 9. TAHAP PENGOLAHAN DATA — P289, P294, P295, P297
# ============================================================
set_par_text(ps[289],
    "Komposisi dataset penelitian disajikan pada Tabel 3.1. Data berasal dari arsip produksi satu part, yaitu "
    "UPPR-CVR LWR-CVR sebanyak 920 citra. Komposisi per kelas cacat: minus collar 235, flash 161, short shot 92, "
    "dan filter media over 67 citra, ditambah 365 citra OK. Berkas kontrak data memuat kode kelas, tingkat "
    "keparahan, dan pemetaan nama folder lapangan ke kode kelas.")

set_par_text(ps[294],
    "2. Penyeragaman taksonomi. Empat kelas cacat ditetapkan bersama tim beserta kode, kategori, tingkat "
    "keparahan, dan warna. Nama folder lapangan dipetakan ke kode kelas, misalnya folder NG - FLASH dipetakan "
    "ke flash dan NG - SHORT MOLD ke short_shot. Hasil pemetaan ditulis pada satu berkas kontrak data yang "
    "menjadi rujukan tunggal bagi berkas model, basis pengetahuan, dan antarmuka.")

set_par_text(ps[295],
    "3. Pemetaan jumlah per kelas. Jumlah citra per kelas dihitung pada part UPPR-CVR LWR-CVR. Folder "
    "NG - SILVER pada part tersebut berisi 0 berkas sehingga tidak menyumbang data, dan cacat silver streak "
    "tidak dimasukkan ke taksonomi karena hanya muncul pada part GRILLE ROOM VENT ASSY yang berada di luar "
    "ruang lingkup penelitian.")

set_par_text(ps[297],
    "5. Pemeriksaan silang. Pada setiap tahap dijalankan aturan yang sama, yaitu jumlah OK ditambah jumlah NG "
    "harus sama dengan total, dan jumlah seluruh kelas cacat harus sama dengan jumlah NG. Hasil akhir: "
    "92 + 161 + 67 + 235 = 555 citra NG, dan 555 + 365 = 920 citra total.")

# ============================================================
# 10. TABEL 3.1 — komposisi dataset
# ============================================================
t = d.tables[4]
# header: No | Kelas | Kode | Severity | Grille | UPPR-CVR | Jumlah  -> hapus kolom Grille (idx 4)
for row in t.rows:
    # hapus sel ke-4 (0-based)
    tr = row._tr
    tcs = tr.findall('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tc')
    if len(tcs) > 4:
        tr.remove(tcs[4])

# sekarang kolom: No | Kelas | Kode | Severity | UPPR-CVR | Jumlah
rows_new = [
    ["1", "short_shot", "D1", "Kritis", "92", "92"],
    ["2", "flash", "D2", "Mayor", "161", "161"],
    ["3", "filter_media_over", "D3", "Mayor", "67", "67"],
    ["4", "minus_collar", "D4", "Kritis", "235", "235"],
    ["-", "OK (tanpa cacat)", "-", "-", "365", "365"],
    ["", "Total", "", "", "920", "920"],
]
for ri, vals in enumerate(rows_new, start=1):
    if ri >= len(t.rows):
        break
    for ci, v in enumerate(vals):
        cell = t.rows[ri].cells[ci]
        set_par_text(cell.paragraphs[0], v)

# ============================================================
# 11. TABEL 3.2 — split
# ============================================================
t5 = d.tables[5]
splits = [
    ["Latih", "80%", "736", "Pelatihan kepala klasifikasi di atas fitur DINOv2"],
    ["Validasi", "10%", "92", "Pemilihan ambang dan pemeriksaan checkpoint"],
    ["Uji", "10%", "92", "Evaluasi akhir precision, recall, dan F1"],
    ["Total", "100%", "920", "Seluruh citra produksi tervalidasi"],
]
for ri, vals in enumerate(splits, start=1):
    for ci, v in enumerate(vals):
        set_par_text(t5.rows[ri].cells[ci].paragraphs[0], v)

# ============================================================
# 12. TABEL 6 — kriteria keberhasilan
# ============================================================
t6 = d.tables[6]
sub_cell(t6.rows[1].cells[3], "Lima kelas cacat dan satu kelas OK", "Empat kelas cacat dan satu kelas OK")

d.save(DST)
print("SAVED:", DST.name)
