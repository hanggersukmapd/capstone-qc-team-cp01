# -*- coding: utf-8 -*-
"""Gambar 3.1/3.2/3.3/4.2 untuk Bab I-V (draft Sukma).
Jalankan: .venv/Scripts/python.exe docs/laporan/build_figures.py
Caption TIDAK ditanam di gambar (Word yang menaruh "Gambar N. M ...").
"""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team")
FIG = ROOT / "docs" / "laporan" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

NAVY = (20, 40, 60)
CYAN = (191, 233, 245)
BLUE = (0, 112, 192)
BLUEF = (222, 238, 250)
RED = (196, 43, 28)
GREY = (90, 90, 90)
SCALE = 2

# Ukuran dasar font di kanvas SCALE=2. Ukuran cetak (pt) ketika gambar dipasang
# selebar 15,5 cm = FS * 439,3 / lebar-desain-gambar. FS 32-34 -> ~8-9 pt cetak,
# setara proposal (sebelumnya FS 15/14 -> ~4 pt, terlalu kecil).
FS_BOX = 34       # label kotak
FS_SMALL = 32     # baris keterangan


def F(size, bold=False):
    cands = ([r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"] if bold
             else [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeui.ttf"])
    cands += [r"C:\Windows\Fonts\calibri.ttf"]
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, int(size) * SCALE)
    return ImageFont.load_default()


def _fit(dr, lines, wpx, hpx, size, bold):
    """Turunkan ukuran font sampai semua baris muat di kotak (jaga tanpa luber)."""
    s = int(size)
    while s > 9:
        f = F(s, bold)
        if max(dr.textlength(ln, font=f) for ln in lines) <= wpx \
                and len(lines) * s * SCALE * 1.3 <= hpx:
            return s
        s -= 1
    return max(9, s)


def txt_c(dr, cx, cy, s, font, fill=(0, 0, 0)):
    tb = dr.textbbox((0, 0), s, font=font)
    dr.text((cx - (tb[2] - tb[0]) / 2, cy - (tb[3] - tb[1]) / 2 - tb[1]), s, font=font, fill=fill)


def txt_l(dr, x, cy, s, font, fill=(0, 0, 0)):
    tb = dr.textbbox((0, 0), s, font=font)
    dr.text((x, cy - (tb[3] - tb[1]) / 2 - tb[1]), s, font=font, fill=fill)


def txt_r(dr, xright, cy, s, font, fill=(0, 0, 0)):
    tb = dr.textbbox((0, 0), s, font=font)
    dr.text((xright - (tb[2] - tb[0]), cy - (tb[3] - tb[1]) / 2 - tb[1]), s, font=font, fill=fill)


def box(dr, cx, cy, w, h, lines, fill=(255, 255, 255), line=NAVY,
        fsize=FS_BOX, bold=True, tcol=(0, 0, 0)):
    cx, cy, w, h = cx * SCALE, cy * SCALE, w * SCALE, h * SCALE
    dr.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=8 * SCALE,
                         fill=fill, outline=line, width=2 * SCALE)
    if isinstance(lines, str):
        lines = [lines]
    fs = _fit(dr, lines, w - 26 * SCALE, h - 20 * SCALE, fsize, bold)
    f = F(fs, bold)
    lh = fs * SCALE * 1.3
    y = cy - (len(lines) - 1) * lh / 2
    for ln in lines:
        txt_c(dr, cx, y, ln, f, tcol)
        y += lh


def arrow_r(dr, x0, x1, y, color=NAVY, width=3):
    y *= SCALE; x0 *= SCALE; x1 *= SCALE; a = 9 * SCALE
    dr.line([(x0, y), (x1 - a, y)], fill=color, width=width * SCALE)
    dr.polygon([(x1, y), (x1 - a, y - a * 0.7), (x1 - a, y + a * 0.7)], fill=color)


def arrow_d(dr, x, y0, y1, color=NAVY, width=3):
    x *= SCALE; y0 *= SCALE; y1 *= SCALE; a = 9 * SCALE
    dr.line([(x, y0), (x, y1 - a if y1 > y0 else y1 + a)], fill=color, width=width * SCALE)
    d = 1 if y1 > y0 else -1
    dr.polygon([(x, y1), (x - a * 0.7, y1 - a * d), (x + a * 0.7, y1 - a * d)], fill=color)


def save(img, path, w):
    img = img.resize((w, int(img.height * w / img.width)), Image.LANCZOS)
    img.save(path)
    print("fig:", path.name, img.size)


def g31(path):
    W, H = 1560, 360
    img = Image.new("RGB", (W * SCALE, H * SCALE), "white"); dr = ImageDraw.Draw(img)
    steps = [["Perumusan", "Masalah"], ["Analisis", "Kebutuhan"], ["Desain", "Arsitektur"],
             ["Implementasi", "& Integrasi"], ["Pengujian &", "Evaluasi"], ["Dokumentasi"]]
    n = len(steps); bw, bh, gap = 226, 165, 26
    total = n * bw + (n - 1) * gap; x0 = (W - total) / 2; cy = H / 2
    for i, s in enumerate(steps):
        cx = x0 + bw / 2 + i * (bw + gap)
        box(dr, cx, cy, bw, bh, s, fill=CYAN if i == 3 else (255, 255, 255), fsize=FS_BOX)
        if i < n - 1:
            arrow_r(dr, x0 + bw + i * (bw + gap) + 2, x0 + bw + i * (bw + gap) + gap - 2, cy)
    save(img, path, 1460)


def g32(path):
    W, H = 1240, 340
    img = Image.new("RGB", (W * SCALE, H * SCALE), "white"); dr = ImageDraw.Draw(img)
    ph = ["Komunikasi", "Perencanaan", "Pemodelan", "Konstruksi", "Penyebaran"]
    n = len(ph); bw, bh, gap = 202, 140, 42
    total = n * bw + (n - 1) * gap; x0 = (W - total) / 2; cy = H / 2
    for i, p in enumerate(ph):
        cx = x0 + bw / 2 + i * (bw + gap)
        box(dr, cx, cy, bw, bh, p, fill=(255, 255, 255), fsize=FS_SMALL)
        if i < n - 1:
            arrow_r(dr, x0 + bw + i * (bw + gap) + 3, x0 + bw + i * (bw + gap) + gap - 3, cy)
    save(img, path, 1200)


def g33(path):
    W, H = 1700, 660
    img = Image.new("RGB", (W * SCALE, H * SCALE), "white"); dr = ImageDraw.Draw(img)
    cy = H / 2
    box(dr, 200, cy, 290, 210, ["Dataset Asli", "Pabrik", "RAW_IMAGE_PARTS/"],
        fill=BLUEF, fsize=FS_SMALL - 2)
    arrow_r(dr, 348, 396, cy)
    cx_mid = 830
    mw, mh = 660, 520
    dr.rounded_rectangle([(cx_mid - mw / 2) * SCALE, (cy - mh / 2) * SCALE,
                          (cx_mid + mw / 2) * SCALE, (cy + mh / 2) * SCALE],
                         radius=8 * SCALE, fill=(255, 255, 255), outline=NAVY, width=2 * SCALE)
    fh = F(FS_SMALL, True); fr = F(FS_SMALL)
    col_l, col_r = cx_mid - 295, cx_mid + 275
    txt_l(dr, col_l * SCALE, (cy - 216) * SCALE, "Kelas", fh, BLUE)
    txt_r(dr, col_r * SCALE, (cy - 216) * SCALE, "Jumlah", fh, BLUE)
    rows = [("short_shot", "266"), ("silver_streak", "260"), ("minus_collar", "235"),
            ("flash", "161"), ("filter_media_over", "67"), ("OK (lolos)", "1.245")]
    y = cy - 152
    for a, b in rows:
        txt_l(dr, col_l * SCALE, y * SCALE, a, fr)
        txt_r(dr, col_r * SCALE, y * SCALE, b, fr)
        y += 45
    dr.line([col_l * SCALE, (cy + 142) * SCALE, col_r * SCALE, (cy + 142) * SCALE],
            fill=(150, 150, 150), width=SCALE)
    txt_l(dr, col_l * SCALE, (cy + 192) * SCALE, "TOTAL", F(FS_SMALL, True), (0, 0, 0))
    txt_r(dr, col_r * SCALE, (cy + 192) * SCALE, "2.234", F(FS_SMALL + 6, True), RED)
    arrow_r(dr, 1166, 1206, cy)
    box(dr, 1475, cy - 118, 430, 175, ["Split 80% Train / 10% Val /",
                                       "10% Test (image-level, folder = label)"], fsize=FS_SMALL - 2)
    box(dr, 1475, cy + 110, 430, 175, ["Evaluasi per kelas:", "accuracy, precision,",
                                       "recall, F1"], fsize=FS_SMALL - 2)
    save(img, path, 1600)


def g42(path):
    W, H = 1680, 800
    img = Image.new("RGB", (W * SCALE, H * SCALE), "white"); dr = ImageDraw.Draw(img)
    top = [["Kamera Kiosk", "getUserMedia"], ["DINOv2 Backbone", "ViT-S/14 + head U-Net"],
           ["Rule Engine", "decide() skor 0-100"], ["Laporan RAG", "hybrid search + LLM"],
           ["Layar Kiosk", "HTML/CSS/JS"]]
    n = len(top); bw, bh, gap = 278, 155, 38
    total = n * bw + (n - 1) * gap; x0 = (W - total) / 2; cy = 160
    centers = []
    for i, lines in enumerate(top):
        cx = x0 + bw / 2 + i * (bw + gap)
        centers.append(cx)
        box(dr, cx, cy, bw, bh, lines, fill=CYAN if i in (1, 2) else (255, 255, 255), fsize=FS_SMALL)
        if i < n - 1:
            arrow_r(dr, x0 + bw + i * (bw + gap) + 2, x0 + bw + i * (bw + gap) + gap - 2, cy)
    # knowledge base: panah NAIK ke Rule Engine & Laporan RAG (sumber knowledge)
    box(dr, 860, 450, 1040, 210, ["Knowledge Base Cacat (data/knowledge/*.md) + Ollama lokal",
                                  "anti-halusinasi: informasi absen -> field \"perlu_konfirmasi\""],
        fill=BLUEF, fsize=FS_SMALL - 2)
    arrow_d(dr, centers[2], 342, 240)
    arrow_d(dr, centers[3], 342, 240)
    # hasil akhir
    box(dr, 860, 690, 1320, 185,
        ["Hasil ke Layar Kiosk: verdict ACCEPT / REVIEW / REJECT + skor 0-100",
         "daftar cacat {class_name, confidence, area_pct}"], fill=(255, 255, 255), fsize=FS_SMALL)
    arrow_d(dr, centers[4], 238, 598, color=RED)
    # legenda: swatch DAN label di kanvas SCALE yang sama (dulu label pakai *SCALE sementara
    # swatch tidak, jadi label tidak terlihat / tertimpa)
    lx, ly = 40, 330
    for i, (c, lab) in enumerate([(CYAN, "Komponen ML/AI"), ((255, 255, 255), "I/O & antarmuka"),
                                  (BLUEF, "Basis pengetahuan")]):
        yy = ly + i * 84
        dr.rectangle([lx * SCALE, yy * SCALE, (lx + 32) * SCALE, (yy + 32) * SCALE],
                     fill=c, outline=NAVY, width=2 * SCALE)
        txt_l(dr, (lx + 46) * SCALE, (yy + 16) * SCALE, lab, F(FS_SMALL - 6))
    save(img, path, 1540)


if __name__ == "__main__":
    g31(FIG / "gambar_3_1_tahapan_pengembangan.png")
    g32(FIG / "gambar_3_2_metode_pengembangan.png")
    g33(FIG / "gambar_3_3_penggunaan_data.png")
    g42(FIG / "gambar_4_2_arsitektur_sistem.png")
    print("done ->", FIG)
