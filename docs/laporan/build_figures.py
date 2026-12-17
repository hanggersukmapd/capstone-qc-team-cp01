# -*- coding: utf-8 -*-
"""Bangun Bab I-V Capstone + gambar 3.1/3.2/3.3/4.2 + isi docx dari template UMB.

Output:
  docs/laporan/figures/gambar_3_1_tahapan_pengembangan.png
  docs/laporan/figures/gambar_3_2_metode_pengembangan.png
  docs/laporan/figures/gambar_3_3_penggunaan_data.png
  docs/laporan/figures/gambar_4_2_arsitektur_sistem.png
  LAPORAN_CAPSTONE_DRAFT_BAB1-5_Sukma_20261206.docx

Menjalankan screenshot kiosk terpisah (browser), disimpan figure_inject; script ini
tinggal baca PNG kiosk kalau sudah ada di docs/laporan/figures/.
"""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team")
FIG = ROOT / "docs" / "laporan" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

NAVY = (23, 42, 58)
CYAN = (0, 173, 216)
GREY = (120, 120, 120)
LGREY = (230, 232, 235)

def _font(size, bold=False):
    cands = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\calibri.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ]
    if bold:
        cands = [r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\calibrib.ttf"] + cands
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def _dragon(dr, x0, y0, x1, y1, steps=10, color=NAVY, width=3, gap=10):
    """Garis panah horizontal dengan 'kepala naga' di ujung kanan (bentuk runcing)."""
    cy = (y0 + y1) // 2
    dr.line([(x0, cy), (x1 - gap, cy)], fill=color, width=width)
    # kepala panah runcing
    dr.polygon([(x1 - gap, cy), (x1 - gap - 8, cy - 7), (x1 - gap - 8, cy + 7)], fill=color)


def _box(dr, cx, cy, w, h, text, sub=None, fill=(255, 255, 255), line=NAVY, tcol=(0, 0, 0), fsize=14, bold=True, subcol=GREY):
    x0, y0 = cx - w // 2, cy - h // 2
    x1, y1 = cx + w // 2, cy + h // 2
    dr.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=fill, outline=line, width=2)
    f = _font(fsize, bold)
    tb = dr.textbbox((0, 0), text, font=f)
    dr.text((cx - (tb[2] - tb[0]) / 2, y0 + (h - (tb[3] - tb[1])) / 2 - 4), text, font=f, fill=tcol)
    if sub:
        f2 = _font(fsize - 4, False)
        tb2 = dr.textbbox((0, 0), sub, font=f2)
        dr.text((cx - (tb2[2] - tb2[0]) / 2, y1 - 22), sub, font=f2, fill=subcol)


def gambar_3_1(path):
    W, H = 1500, 700
    img = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(img)
    steps = ["Perumusan\nMasalah", "Analisis\nKebutuhan", "Desain\nArsitektur",
             "Implementasi\n& Integrasi", "Pengujian &\nEvaluasi", "Dokumentasi &\nPenyusunan\nLaporan"]
    n = len(steps)
    bw, bh, gap = 210, 130, 40
    total = n * bw + (n - 1) * gap
    x0 = (W - total) // 2
    cy = H // 2 - 20
    for i, s in enumerate(steps):
        cx = x0 + bw // 2 + i * (bw + gap)
        fill = CYAN if i == 3 else (255, 255, 255)
        _box(dr, cx, cy, bw, bh, s, fill=fill, line=NAVY, fsize=15)
        if i < n - 1:
            _dragon(dr, x0 + bw + i * (bw + gap) + 6, cy, x0 + bw + i * (bw + gap) + gap, cy)
    dr.text((W // 2, H - 40), "Tahapan Pengembangan Capstone", font=_font(18, True), fill=NAVY)
    img.save(path)
    print("fig:", path.name)


def gambar_3_2(path):
    W, H = 1000, 760
    img = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(img)
    # spiral waterfall
    cy0 = H // 2 + 40
    x = 120
    ph = ["Komunikasi", "Perencanaan", "Pemodelan", "Konstruksi", "Penyebaran"]
    y_offs = [0, 0, -110, 0, 0]
    for i, p in enumerate(ph):
        cx = x + i * 190
        cy = cy0 + y_offs[i]
        _box(dr, cx, cy, 160, 92, p, fsize=15, fill=(255, 255, 255))
        if i < len(ph) - 1:
            _dragon(dr, cx + 86, cy, cx + 172, cy)
    dr.text((W // 2, H - 50), "Metode Pengembangan (Waterfall: Komunikasi -> Penyebaran)",
            font=_font(16, True), fill=NAVY)
    img.save(path)
    print("fig:", path.name)


def gambar_3_3(path):
    W, H = 1500, 620
    img = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(img)
    # sumber -> kelas -> split
    src = Image.new("RGB", (300, 160), "white"); s = ImageDraw.Draw(src)
    _box(s, 150, 80, 290, 150, "Dataset Asli Pabrik\nRAW_IMAGE_PARTS/", fill=(224, 247, 250), fsize=15)
    img.paste(src, (60, 160))
    # panah
    for cxa in (360, 690):
        _dragon(dr, cxa, 240, cxa + 90, 240)
    cls = Image.new("RGB", (300, 300), "white"); c2 = ImageDraw.Draw(cls)
    _box(c2, 150, 150, 290, 290, "", fsize=12)
    rows = [("5 Kelas Cacat (NG)", "1.245 OK"),
            ("short_shot 266", "flash 161"),
            ("silver_streak 260", "minus_collar 235"),
            ("filter_media_over 67", "Total 2.234")]
    fy = 40
    for a, b in rows:
        f = _font(15, True if a.startswith("5") else False)
        f2 = _font(15, True if b.startswith("1.245") else False)
        c2.text((150 - 130, fy), a, font=f, fill=(0, 0, 0))
        c2.text((150 + 10, fy), b, font=f2, fill=(0, 0, 0))
        fy += 62
    img.paste(cls, (460, 110))
    _dragon(dr, 780, 255, 870, 255)
    sp = Image.new("RGB", (380, 300), "white"); s3 = ImageDraw.Draw(sp)
    _box(s3, 190, 55, 370, 90, "Split Data\n80% Train 20% Test", fsize=15)
    _box(s3, 190, 190, 370, 90, "Klasifikasi Image-level\nper gambar (folder = label)", fsize=15)
    img.paste(sp, (880, 90))
    dr.text((W // 2, H - 40), "Penggunaan Data (2.234 gambar, 5 kelas NG + OK)", font=_font(17, True), fill=NAVY)
    img.save(path)
    print("fig:", path.name)


def gambar_4_2(path):
    W, H = 1600, 720
    img = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(img)
    top = ["Kamera Kiosk\n(getUserMedia)", "DINOv2 Backbone\n(ViT-S/14) + Head U-Net",
           "Rule Engine\ndecide() skor 0-100", "RAG Report\nHybrid search + LLM", "Layar Kiosk\nHTML/CSS/JS"]
    n = len(top)
    bw, bh, gap = 260, 130, 50
    total = n * bw + (n - 1) * gap
    x0 = (W - total) // 2
    cy = 170
    for i, s in enumerate(top):
        cx = x0 + bw // 2 + i * (bw + gap)
        fill = CYAN if i in (1, 2) else (255, 255, 255)
        _box(dr, cx, cy, bw, bh, s, fill=fill, fsize=14)
        if i < n - 1:
            _dragon(dr, x0 + bw + i * (bw + gap) + 4, cy, x0 + bw + i * (bw + gap) + gap, cy)
    # lapisan bawah
    _box(dr, W // 2, 430, 900, 90, "Knowledge Base Cacat (data/knowledge/) + Ollama lokal\n(catatan anti-halusinasi: perlu_konfirmasi)",
         fill=(224, 247, 250), fsize=14)
    # panah turun ke KB
    _dragon(dr, W // 2 - 250, 300, W // 2 - 250, 360, width=2)
    _dragon(dr, W // 2 + 250, 300, W // 2 + 250, 360, width=2)
    # keterangan output
    _box(dr, W // 2, 600, 1100, 90,
         "Output: ACCEPT / REVIEW / REJECT + skor + daftar cacat {class_name, confidence, area_pct}",
         fill=(255, 255, 255), fsize=15)
    dr.text((W // 2, H - 40), "Arsitektur Sistem Inspeksi Cacat (Klasifikasi, bukan deteksi box)",
            font=_font(17, True), fill=NAVY)
    img.save(path)
    print("fig:", path.name)


if __name__ == "__main__":
    gambar_3_1(FIG / "gambar_3_1_tahapan_pengembangan.png")
    gambar_3_2(FIG / "gambar_3_2_metode_pengembangan.png")
    gambar_3_3(FIG / "gambar_3_3_penggunaan_data.png")
    gambar_4_2(FIG / "gambar_4_2_arsitektur_sistem.png")
    print("done ->", FIG)
