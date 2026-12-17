# -*- coding: utf-8 -*-
"""Gambar baru sesuai arahan Bu Dhany (14 Des 2026): Gantt 4.4.x + wireframe kiosk.

Gaya: abu-abu/navy, tanpa ikon, sama dengan wireframe dashboard yang sudah ada
(build_figures_uts.py). Output ke docs/laporan/figures/.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team")
FIG = ROOT / "docs" / "laporan" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

NAVY = (23, 42, 58)
LGREY = (235, 238, 242)
MGREY = (120, 120, 120)
DGREY = (170, 175, 180)

MONTHS = ["Des\n2026", "Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul\n2027"]

# (label, bulan_mulai 0-based, durasi bulan)
TASKS = [
    ("Audit data & penetapan taksonomi 5 kelas + 1 OK", 0.0, 0.8),
    ("Penyusunan kontrak data dan pembagian subset", 0.4, 0.9),
    ("Rancangan antarmuka kiosk (wireframe)", 0.7, 1.3),
    ("Perbaikan dan verifikasi checkpoint model", 1.0, 2.0),
    ("Mesin aturan dan basis pengetahuan (RAG)", 2.0, 1.5),
    ("Dashboard rekapitulasi & konsistensi angka", 3.0, 1.5),
    ("Evaluasi metrik model (accuracy, precision, recall, F1)", 4.0, 1.2),
    ("Uji kegunaan antarmuka dan uji lapangan terbatas", 5.0, 1.5),
    ("Penulisan laporan Tugas Akhir dan artikel", 6.0, 1.8),
]


def gantt(path):
    n = len(TASKS)
    fig, ax = plt.subplots(figsize=(11.0, 3.9), dpi=220)
    for i, (label, start, dur) in enumerate(TASKS):
        y = n - 1 - i
        ax.broken_barh([(start, dur)], (y - 0.32, 0.64),
                       facecolors="#d9dee4", edgecolors="#172a3a", linewidth=0.9)
        ax.text(start + dur / 2, y, f"{dur:.1f}".replace(".", ",") + " bln",
                ha="center", va="center", fontsize=7.5, color="#172a3a")
    ax.set_yticks(range(n))
    ax.set_yticklabels([t[0] for t in reversed(TASKS)], fontsize=8.2, color="#172a3a")
    ax.set_xticks([i + 0.5 for i in range(len(MONTHS))])
    ax.set_xticklabels(MONTHS, fontsize=8.2, color="#172a3a")
    ax.set_xlim(0, len(MONTHS))
    ax.set_ylim(-0.7, n - 0.3)
    ax.grid(axis="x", linestyle=":", linewidth=0.6, color="#b6bcc3")
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#5a6472")
    ax.tick_params(axis="x", length=0, pad=4)
    ax.tick_params(axis="y", length=0)
    ax.set_title("Rencana Implementasi Capstone menuju Tugas Akhir (Des 2026 - Jul 2027)",
                 fontsize=9.5, color="#172a3a", loc="left", pad=8)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)
    print("fig:", path.name)


def _font(size, bold=False):
    cands = [r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
             r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf"]
    for c in cands:
        try:
            return ImageFont.truetype(c, size)
        except OSError:
            pass
    return ImageFont.load_default()


def wireframe_kiosk(path):
    """Wireframe halaman 1: kiosk operator. Kotak abu-abu + label, tanpa warna."""
    W, H = 1600, 900
    img = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(img)
    dr.rounded_rectangle([30, 30, W - 30, H - 30], radius=14, outline=NAVY, width=3, fill=(252, 252, 253))
    # header
    dr.rectangle([30, 30, W - 30, 112], fill=NAVY)
    dr.text((60, 58), "KIOSK INSPEKSI MUTU — LAYAR OPERATOR (wireframe)",
            font=_font(26, True), fill=(255, 255, 255))
    dr.text((W - 470, 62), "GRILLE ROOM VENT ASSY  |  SHIFT 2  |  14:32",
            font=_font(18, False), fill=(210, 216, 222))

    def box(x0, y0, x1, y1, label, sub=None, fill=LGREY, fs=20, bold=True, dash=False):
        dr.rectangle([x0, y0, x1, y1], outline=DGREY if dash else NAVY,
                     width=2, fill=fill)
        dr.text((x0 + 18, y0 + 14), label, font=_font(fs, bold), fill=NAVY)
        if sub:
            yy = y0 + 20 + fs + 8
            for line in sub:
                dr.text((x0 + 18, yy), line, font=_font(fs - 5, False), fill=MGREY)
                yy += fs - 1

    # kolom kiri: umpan citra + verdict + skor
    box(60, 140, 980, 620, "UMPAN KAMERA / CITRA PRODUK",
        ["[ area citra produk yang diperiksa ]", "", "kotak abu-abu = pengganti gambar citra"],
        fill=(238, 240, 242), fs=22)
    dr.rectangle([60, 640, 980, 786], outline=NAVY, width=3, fill=(228, 231, 235))
    dr.text((92, 656), "VERDICT", font=_font(18, True), fill=MGREY)
    dr.text((92, 678), "REJECT", font=_font(56, True), fill=NAVY)
    dr.text((470, 656), "SKOR", font=_font(18, True), fill=MGREY)
    dr.text((470, 678), "31 / 100", font=_font(56, True), fill=NAVY)
    dr.text((92, 748), "short_shot (D1)  •  kritis  •  luas 3,40 %", font=_font(17, False), fill=NAVY)
    # footer agregat
    for i, (lab, val) in enumerate([("TOTAL HARI INI", "2.234"), ("OK", "1.245"), ("NG", "989")]):
        x0 = 60 + i * 312
        dr.rectangle([x0, 800, x0 + 292, 866], outline=DGREY, width=2, fill="white")
        dr.text((x0 + 16, 812), lab, font=_font(15, True), fill=MGREY)
        dr.text((x0 + 16, 834), val, font=_font(26, True), fill=NAVY)

    # kolom kanan: panel keterangan
    box(1010, 140, 1540, 470, "PANEL KETERANGAN",
        ["KELAS CACAT : short_shot (D1)",
         "KATEGORI : dimensional",
         "SEVERITY : kritis",
         "LUAS AREA : 3,40 %",
         "KEYAKINAN MODEL : 92 %",
         "TINDAKAN : rework / scrap"], fs=20)
    box(1010, 490, 1540, 700, "REKOMENDASI (basis pengetahuan)",
        ["- penyebab: tekanan injeksi rendah,", "  material dingin di rongga cetakan",
         "- tindakan: naikkan holding pressure,", "  periksa suhu barel",
         "- rujukan: KB short_shot (BM25+dense)"], fs=20)
    box(1010, 720, 1540, 866, "TOMBOL / AKSI",
        ["[ SETUJUI VERDICT ]     [ PERIKSA ULANG ]", "[ LIHAT RIWAYAT ]       [ PANGGIL SUPERVISOR ]"],
        fill=(238, 240, 242), fs=18, bold=False, dash=True)
    img.save(path)
    print("fig:", path.name)


if __name__ == "__main__":
    gantt(FIG / "gambar_gantt_rencana.png")
    wireframe_kiosk(FIG / "gambar_wireframe_kiosk.png")
    print("done ->", FIG)
