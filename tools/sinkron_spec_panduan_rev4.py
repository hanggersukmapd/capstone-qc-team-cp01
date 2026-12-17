# -*- coding: utf-8 -*-
"""Sinkronkan docs/spec_panduan_demo.json ke angka rev4 (1 part, 4 kelas, 920 citra).

Idempoten: kalau dijalankan dua kali hasilnya sama.
"""
import json
import pathlib

SPEC = pathlib.Path(__file__).resolve().parent.parent / "docs" / "spec_panduan_demo.json"

data = json.loads(SPEC.read_text(encoding="utf-8"))
b = data["blocks"]
changed = []


def set_item(block_idx, item_idx, new_text, old_prefix):
    items = b[block_idx]["items"]
    assert items[item_idx].startswith(old_prefix), (
        f"block {block_idx} item {item_idx} tidak diawali {old_prefix!r}: {items[item_idx][:60]!r}"
    )
    items[item_idx] = new_text
    changed.append(f"block {block_idx} item {item_idx}")


def set_text(block_idx, new_text, old_prefix):
    assert b[block_idx]["text"].startswith(old_prefix), (
        f"block {block_idx} text tidak diawali {old_prefix!r}"
    )
    b[block_idx]["text"] = new_text
    changed.append(f"block {block_idx} text")


def set_cell(block_idx, row_idx, col_idx, new_text):
    b[block_idx]["rows"][row_idx][col_idx] = new_text
    changed.append(f"block {block_idx} row {row_idx} col {col_idx}")


def set_row(block_idx, row_idx, new_row):
    b[block_idx]["rows"][row_idx] = new_row
    changed.append(f"block {block_idx} row {row_idx} (ganti baris)")


# --- 2. Wafiq: asal data ---------------------------------------------------
set_item(
    32, 0,
    "Sumber data: arsip produksi injection molding manual, satu part sesuai scope "
    "revisi 17 Desember 2026, yaitu PART UPPR-CVR LWR-CVR.",
    "Sumber data:",
)
set_item(
    32, 1,
    "Total 920 citra, terdiri atas 555 citra NG dan 365 citra OK, dengan rasio NG "
    "terhadap OK sebesar 1,52 banding 1.",
    "Total 2.234 citra",
)
set_item(
    32, 2,
    "Empat kelas cacat final ditambah satu kelas OK. Sebaran: minus_collar 235, "
    "flash 161, short_shot 92, filter_media_over 67, OK 365.",
    "Lima kelas cacat final",
)
set_item(
    32, 3,
    "Setiap kelas diberi kode, kategori, dan severity. Kode D1 sampai D4, kategori "
    "Dimensional, severity kritis atau mayor.",
    "Setiap kelas diberi kode",
)

# tabel 4 kelas
b[34]["header"] = ["Kode", "Kelas", "Kategori", "Severity", "Jumlah", "Part asal"]
b[34]["rows"] = [
    ["D1", "short_shot", "Dimensional", "kritis", "92", "UPPR-CVR 92"],
    ["D2", "flash", "Dimensional", "mayor", "161", "UPPR-CVR 161"],
    ["D3", "filter_media_over", "Dimensional", "mayor", "67", "UPPR-CVR 67"],
    ["D4", "minus_collar", "Dimensional", "kritis", "235", "UPPR-CVR 235"],
    ["\u2014", "OK", "\u2014", "none", "365", "UPPR-CVR 365"],
]
changed.append("block 34 tabel 4 kelas")

set_text(
    35,
    "Pemeriksaan aritmetika yang harus bisa diucapkan tanpa melihat catatan: "
    "92 + 161 + 67 + 235 sama dengan 555. Lalu 555 + 365 sama dengan 920.",
    "Pemeriksaan aritmetika",
)

set_item(
    38, 0,
    "Nama kelas yang muncul di aplikasi, yaitu short_shot, flash, filter_media_over, "
    "dan minus_collar, berasal dari taksonomi ini. Bukan nama karangan programmer.",
    "Nama kelas yang muncul",
)
set_item(
    38, 1,
    "Kata severity kritis dan mayor yang muncul di modal keterangan juga berasal dari "
    "taksonomi ini. Kata kritis berarti cacat yang membuat part langsung ditolak.",
    "Kata severity kritis",
)
set_text(
    40,
    "Kelas dan severity di aplikasi bukan karangan programmer. Itu hasil taksonomi "
    "dataset: 920 citra, 555 NG di empat kelas, 365 OK. Jadi ketika aplikasi menulis "
    "tolak karena cacat kritis, kata kritis itu sudah didefinisikan di data, bukan "
    "diputuskan di antarmuka.",
    "Kelas dan severity di aplikasi",
)

set_item(
    42, 1,
    "Scope dipersempit ke satu part, sehingga kelas tidak lagi tercampur antar part. "
    "Part GRILLE ROOM VENT ASSY sebanyak 1.314 citra dan kelas silver_streak keluar "
    "dari dataset penelitian. Keduanya tetap ada di disk sebagai arsip, tidak diindeks.",
    "Kelas tidak seimbang antar part",
)
set_item(
    42, 3,
    "Folder NG SILVER di part UPPR-CVR kosong, nol berkas, sehingga kelas silver_streak "
    "keluar dari taksonomi. Ini disebut terbuka agar tidak dianggap data hilang.",
    "Satu folder pada dataset",
)

# tabel tanya jawab bagian 2
set_row(44, 0, ["Datanya dari mana?",
                "Arsip produksi injection molding manual, satu part PART UPPR-CVR LWR-CVR, "
                "dikumpulkan sebagai citra berlabel per folder kelas."])
set_row(44, 1, ["Kenapa hanya empat kelas, bukan dua belas?",
                "Taksonomi awal dua belas kelas disederhanakan menjadi empat kelas final "
                "ditambah OK, karena hanya kelas dengan bukti cukup yang dapat dilatih dan "
                "dievaluasi."])

# --- 3. Rifan: model -------------------------------------------------------
set_item(
    60, 2,
    "Checkpoint yang ada hanya mencakup tiga kelas cacat, yaitu short_shot, flash, dan "
    "minus_collar. Kelas filter_media_over belum ada di dalam bobot model. Ini "
    "keterbatasan nyata, bukan detail teknis kecil.",
    "Checkpoint yang ada hanya mencakup tiga kelas",
)
set_row(63, 0, ["Modelnya apa?",
                "DINOv2 dengan dekoder segmentasi, empat kelas cacat ditambah latar belakang "
                "sesuai rancangan kontrak, dengan checkpoint aktif baru mencakup tiga kelas."])

# --- 5. alur demo ----------------------------------------------------------
set_cell(101, 1, 3,
         "Asal data: 920 citra, 555 NG dan 365 OK, empat kelas, arti severity")

# --- 7. larangan -----------------------------------------------------------
set_item(
    119, 2,
    "Jangan menyebut model sudah mendeteksi empat kelas. Checkpoint yang ada baru "
    "mencakup tiga kelas.",
    "Jangan menyebut model sudah mendeteksi",
)

# --- lampiran angka --------------------------------------------------------
b[124]["rows"] = [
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
]
changed.append("block 124 tabel lampiran angka")

SPEC.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("OK -", len(changed), "perubahan:")
for c in changed:
    print("  -", c)
