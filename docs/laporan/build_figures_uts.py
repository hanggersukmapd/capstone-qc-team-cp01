# -*- coding: utf-8 -*-
"""Gambar tambahan sesuai cakupan UTS (kerangka pemikiran 2.1, alur olah data, dashboard).

Output ke docs/laporan/figures/.
"""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team")
FIG = ROOT / "docs" / "laporan" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

NAVY = (23, 42, 58)
CYAN = (0, 173, 216)
LGREY = (235, 238, 242)
MGREY = (120, 120, 120)
ORANGE = (214, 108, 0)
RED = (200, 40, 40)
GREEN = (30, 140, 70)


def _font(size, bold=False):
    cands = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
    ]
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def _wrap(dr, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if dr.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _box(dr, cx, cy, w, h, text, fill=(255, 255, 255), line=NAVY, fsize=15,
         tcol=(0, 0, 0), bold=True, radius=10):
    x0, y0, x1, y1 = cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2
    dr.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=line, width=2)
    f = _font(fsize, bold)
    lines = []
    for seg in text.split("\n"):
        lines += _wrap(dr, seg, f, w - 24)
    lh = fsize + 5
    ty = cy - (len(lines) * lh) // 2
    for ln in lines:
        tw = dr.textlength(ln, font=f)
        dr.text((cx - tw / 2, ty), ln, font=f, fill=tcol)
        ty += lh


def _arrow_v(dr, cx, y0, y1, color=NAVY, w=3):
    dr.line([(cx, y0), (cx, y1 - 12)], fill=color, width=w)
    dr.polygon([(cx, y1), (cx - 8, y1 - 14), (cx + 8, y1 - 14)], fill=color)


def gambar_2_1(path):
    """Kerangka pemikiran — alur masalah -> olah data -> model -> dashboard -> evaluasi.

    Font 28 px di kanvas 1200 px + dipasang 14,5 cm di Word -> ~9,6 pt cetak
    (sebelumnya 15 px di 12,5 cm -> ~4,4 pt, terlalu kecil). Tinggi kotak dihitung
    dari jumlah baris hasil wrap, jadi teks besar tidak meluber.
    """
    W = 1200
    FS = 28
    bw = 860
    lh = FS + 6
    pad = 34
    gap = 52
    margin = 44
    nodes = [
        ("MASALAH\nInspeksi manual lambat, subjektif, standar antaroperator berbeda;\n"
         "keputusan mutu tidak tercatat dan tidak dapat diaudit", (252, 240, 240), RED),
        ("PENGUMPULAN & AUDIT DATA\n2.234 citra produksi nyata (2 part), 989 NG + 1.245 OK;\n"
         "pembersihan berkas rusak dan citra tidak utuh", LGREY, NAVY),
        ("PENGOLAHAN DATA & TAKSONOMI\n5 kelas cacat + 1 OK, kontrak data konsisten;\n"
         "pembagian 80% latih / 10% validasi / 10% uji", (224, 247, 250), NAVY),
        ("KLASIFIKASI & KEPUTUSAN\nDINOv2 (fitur pra-latih) + kepala klasifikasi;\n"
         "mesin aturan -> skor 0-100 + verdict ACCEPT/REVIEW/REJECT", (224, 247, 250), NAVY),
        ("DASHBOARD & ANTARMUKA (UI/UX)\nKiosk kontras tinggi: verdict, panel keterangan, "
         "agregat OK/NG;\nrekomendasi RAG dari basis pengetahuan", (235, 255, 240), GREEN),
        ("EVALUASI\nAkurasi, precision, recall, F1 pada data uji;\n"
         "uji kegunaan antarmuka dan konsistensi angka dashboard", LGREY, NAVY),
    ]
    f = _font(FS, True)
    # ukur dulu: butuh kanvas setinggi apa
    probe = Image.new("RGB", (10, 10))
    pd = ImageDraw.Draw(probe)
    heights = []
    for txt, _, _ in nodes:
        n = 0
        for seg in txt.split("\n"):
            n += len(_wrap(pd, seg, f, bw - 40))
        heights.append(n * lh + pad)
    H = margin * 2 + sum(heights) + gap * (len(nodes) - 1)

    img = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(img)
    cx = W // 2
    y = margin
    for i, (txt, fill, line) in enumerate(nodes):
        _box(dr, cx, y + heights[i] // 2, bw, heights[i], txt, fill=fill, line=line, fsize=FS)
        y += heights[i]
        if i < len(nodes) - 1:
            _arrow_v(dr, cx, y, y + gap, w=4)
        y += gap
    img.save(path)
    print("fig:", path.name, img.size)


def gambar_3_4(path):
    """Alur pengolahan data (audit -> anotasi -> split -> siap latih/uji)."""
    W, H = 1500, 720
    img = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(img)
    steps = [
        ("1. Audit Integritas\ncek file rusak,\ncitra tidak utuh", LGREY),
        ("2. Anotasi Tingkat\nGambar\n(folder = label)", LGREY),
        ("3. Kontrak Data\n5 kelas cacat + 1 OK\n(kode, severity, warna)", (224, 247, 250)),
        ("4. Pembagian Subset\n80% latih / 10% validasi /\n10% uji (seed tetap)", LGREY),
        ("5. Siap Latih & Uji\nrekap jumlah per kelas\ndijaga konsisten", (235, 255, 240)),
    ]
    n = len(steps)
    bw, bh, gap = 250, 150, 40
    total = n * bw + (n - 1) * gap
    x0 = (W - total) // 2
    cy = H // 2 - 30
    for i, (s, fill) in enumerate(steps):
        cx = x0 + bw // 2 + i * (bw + gap)
        _box(dr, cx, cy, bw, bh, s, fill=fill, fsize=13)
        if i < n - 1:
            xa = x0 + bw + i * (bw + gap)
            dr.line([(xa + 6, cy), (xa + gap - 14, cy)], fill=NAVY, width=3)
            dr.polygon([(xa + gap - 2, cy), (xa + gap - 16, cy - 7), (xa + gap - 16, cy + 7)], fill=NAVY)
    dr.text((W // 2, H - 50), "Alur Pengolahan Data Penelitian (2.234 citra, 6 kelas)",
            font=_font(17, True), fill=NAVY)
    img.save(path)
    print("fig:", path.name)


def gambar_4_6(path):
    """Wireframe dashboard rekapitulasi (bar distribusi cacat + indikator agregat)."""
    W, H = 1600, 900
    img = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(img)
    # frame layar
    dr.rounded_rectangle([30, 30, W - 30, H - 30], radius=14, outline=NAVY, width=3, fill=(250, 251, 252))
    dr.rectangle([30, 30, W - 30, 110], fill=NAVY)
    dr.text((60, 58), "DASHBOARD MUTU — REKAPITULASI INSPEKSI (wireframe)", font=_font(26, True), fill=(255, 255, 255))
    # kartu agregat
    cards = [("TOTAL", "2.234", NAVY), ("OK", "1.245", GREEN), ("NG", "989", RED), ("% NG", "44,3%", ORANGE)]
    cw, ch, cg = 340, 150, 30
    x = 70
    y = 150
    for label, val, col in cards:
        dr.rounded_rectangle([x, y, x + cw, y + ch], radius=10, outline=col, width=2, fill="white")
        dr.text((x + 24, y + 22), label, font=_font(18, True), fill=MGREY)
        dr.text((x + 24, y + 62), val, font=_font(46, True), fill=col)
        x += cw + cg
    # panel bar distribusi kelas cacat
    px0, py0, px1, py1 = 70, 340, 980, 840
    dr.rounded_rectangle([px0, py0, px1, py1], radius=10, outline=NAVY, width=2, fill="white")
    dr.text((px0 + 24, py0 + 18), "Distribusi Kelas Cacat (NG)", font=_font(20, True), fill=NAVY)
    data = [("short_shot", 266, RED), ("silver_streak", 260, ORANGE),
            ("minus_collar", 235, (150, 60, 150)), ("flash", 161, CYAN),
            ("filter_media_over", 67, GREEN)]
    bx = px0 + 190
    by = py0 + 90
    maxv = 266
    barw = 620
    for name, val, col in data:
        dr.text((px0 + 24, by + 6), name, font=_font(15, False), fill=(0, 0, 0))
        w = int(barw * val / maxv)
        dr.rectangle([bx, by, bx + w, by + 34], fill=col)
        dr.text((bx + w + 10, by + 6), str(val), font=_font(15, True), fill=(0, 0, 0))
        by += 62
    dr.text((px0 + 24, py1 - 46), "Total NG 989 dari 2.234 citra (44,3%)",
            font=_font(15, False), fill=MGREY)
    # panel tren / verdict
    qx0, qy0, qx1, qy1 = 1020, 340, 1530, 840
    dr.rounded_rectangle([qx0, qy0, qx1, qy1], radius=10, outline=NAVY, width=2, fill="white")
    dr.text((qx0 + 24, qy0 + 18), "Rekap Verdict Keputusan", font=_font(20, True), fill=NAVY)
    vy = qy0 + 90
    for label, val, col in [("ACCEPT", "1.245", GREEN), ("REVIEW", "312", ORANGE), ("REJECT", "677", RED)]:
        dr.rounded_rectangle([qx0 + 24, vy, qx1 - 24, vy + 90], radius=8, outline=col, width=2, fill="white")
        dr.text((qx0 + 44, vy + 26), label, font=_font(22, True), fill=col)
        dr.text((qx1 - 44 - dr.textlength(val, font=_font(34, True)), vy + 22), val, font=_font(34, True), fill=col)
        vy += 110
    dr.text((qx0 + 24, qy1 - 66), "Angka konsisten dengan data sumber", font=_font(14, False), fill=MGREY)
    dr.text((qx0 + 24, qy1 - 44), "(Total = OK + NG, %NG = NG/Total)", font=_font(14, False), fill=MGREY)
    img.save(path)
    print("fig:", path.name)


if __name__ == "__main__":
    gambar_2_1(FIG / "gambar_2_1_kerangka_pemikiran.png")
    gambar_3_4(FIG / "gambar_3_4_alur_olah_data.png")
    gambar_4_6(FIG / "gambar_4_6_dashboard_wireframe.png")
    print("done ->", FIG)
