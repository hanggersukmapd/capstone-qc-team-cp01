# -*- coding: utf-8 -*-
"""Gambar 3.3 baru: prototipe berulang (Prototype, Pressman) untuk Bab III 3.3.

Mengganti gambar lama yang menampilkan tahapan linear "Komunikasi ->
Perencanaan -> Pemodelan -> Konstruksi -> Penyebaran" (Waterfall, bukan
Prototype) sehingga caption dan gambar tidak bertentangan lagi.

Jalankan: .venv/Scripts/python.exe docs/laporan/build_figure_prototype.py
"""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team")
FIG = ROOT / "docs" / "laporan" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

NAVY = (20, 40, 60)
CYAN = (191, 233, 245)
BLUEF = (222, 238, 250)
RED = (196, 43, 28)
GREY = (90, 90, 90)
SCALE = 2


def F(size, bold=False):
    cands = ([r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"] if bold
             else [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeui.ttf"])
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, int(size) * SCALE)
    return ImageFont.load_default()


def txt_c(dr, cx, cy, s, font, fill=(0, 0, 0)):
    tb = dr.textbbox((0, 0), s, font=font)
    dr.text((cx - (tb[2] - tb[0]) / 2, cy - (tb[3] - tb[1]) / 2 - tb[1]), s, font=font, fill=fill)


def box(dr, cx, cy, w, h, lines, fill=(255, 255, 255), line=NAVY, fsize=30):
    cx, cy, w, h = cx * SCALE, cy * SCALE, w * SCALE, h * SCALE
    dr.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                         radius=8 * SCALE, fill=fill, outline=line, width=2 * SCALE)
    lh = fsize * SCALE * 1.35
    y = cy - (len(lines) - 1) * lh / 2
    f = F(fsize, True)
    for ln in lines:
        txt_c(dr, cx, y, ln, f)
        y += lh


def arrow(dr, p0, p1, color=NAVY, width=3, curve=0):
    """Panah lurus atau lengkung (kurva kuadratik sederhana lewat titik kontrol)."""
    (x0, y0), (x1, y1) = (p0[0] * SCALE, p0[1] * SCALE), (p1[0] * SCALE, p1[1] * SCALE)
    a = 11 * SCALE
    if curve == 0:
        dr.line([(x0, y0), (x1, y1)], fill=color, width=width * SCALE)
    else:
        # paruh-paruh: titik kontrol di tengah digeser jauh (melengkung ke atas/bawah)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + curve * SCALE
        pts = []
        for i in range(25):
            t = i / 24
            qx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t ** 2 * x1
            qy = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t ** 2 * y1
            pts.append((qx, qy))
        dr.line(pts, fill=color, width=width * SCALE, joint="curve")
    # kepala panah berdasarkan arah akhir
    if curve == 0:
        dx, dy = x1 - x0, y1 - y0
    else:
        dx, dy = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
    n = max(1.0, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / n, dy / n
    bx, by = x1 - ux * a, y1 - uy * a
    px, py = -uy, ux
    dr.polygon([(x1, y1), (bx + px * a * 0.55, by + py * a * 0.55),
                (bx - px * a * 0.55, by - py * a * 0.55)], fill=color)


def poly_arrow(dr, pts, color=NAVY, width=3):
    """Panah bersiku (polyline) dengan kepala panah di titik terakhir."""
    p = [(x * SCALE, y * SCALE) for x, y in pts]
    a = 11 * SCALE
    dr.line(p, fill=color, width=width * SCALE, joint="curve")
    (x0, y0), (x1, y1) = p[-2], p[-1]
    dx, dy = x1 - x0, y1 - y0
    n = max(1.0, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / n, dy / n
    bx, by = x1 - ux * a, y1 - uy * a
    px, py = -uy, ux
    dr.polygon([(x1, y1), (bx + px * a * 0.55, by + py * a * 0.55),
                (bx - px * a * 0.55, by - py * a * 0.55)], fill=color)


def build(path):
    W, H = 1500, 700
    img = Image.new("RGB", (W * SCALE, H * SCALE), "white")
    dr = ImageDraw.Draw(img)

    # Siklus Prototype (Pressman), tertutup searah jarum jam:
    # Komunikasi -> Perancangan cepat -> Pembentukan prototipe -> Evaluasi pengguna
    # -> Perbaikan prototipe -> kembali ke Komunikasi.
    top_y, bot_y = 150, 440
    bw, bh = 340, 150
    lx, cx, rx = 260, 750, 1240

    box(dr, lx, top_y, bw, bh, ["Komunikasi", "(kebutuhan pengguna)"], fill=CYAN)
    box(dr, cx, top_y, bw, bh, ["Perancangan cepat", "(quick design)"], fill=CYAN)
    box(dr, rx, top_y, bw, bh, ["Pembentukan", "prototipe"], fill=BLUEF)
    box(dr, rx, bot_y, bw, bh, ["Evaluasi", "pengguna"], fill=BLUEF)
    box(dr, cx, bot_y, bw, bh, ["Perbaikan", "prototipe"], fill=(255, 255, 255))

    arrow(dr, (lx + bw / 2 + 6, top_y), (cx - bw / 2 - 6, top_y))
    arrow(dr, (cx + bw / 2 + 6, top_y), (rx - bw / 2 - 6, top_y))
    arrow(dr, (rx, top_y + bh / 2 + 6), (rx, bot_y - bh / 2 - 6))
    arrow(dr, (rx - bw / 2 - 6, bot_y), (cx + bw / 2 + 6, bot_y))
    # siklus tertutup: Perbaikan -> kiri -> naik -> masuk sisi bawah Komunikasi
    poly_arrow(dr, [(cx - bw / 2 - 6, bot_y), (lx, bot_y), (lx, top_y + bh / 2 + 6)], color=RED)

    f = F(26, True)
    txt_c(dr, ((lx + cx) / 2) * SCALE, (top_y - 128) * SCALE, "siklus prototipe", f, GREY)
    txt_c(dr, 860 * SCALE, (bot_y + 88) * SCALE, "kembali ke komunikasi", F(24, True), RED)

    # pita iterasi
    dr.rounded_rectangle([lx * SCALE, (bot_y + 128) * SCALE, rx * SCALE, (bot_y + 188) * SCALE],
                         radius=6 * SCALE, fill=(245, 245, 245), outline=GREY, width=SCALE)
    txt_c(dr, ((lx + rx) / 2) * SCALE, (bot_y + 158) * SCALE,
          "4 iterasi: (1) kontrak data  (2) model & layanan  (3) aturan & RAG  (4) antarmuka web",
          F(24), (60, 60, 60))

    img = img.resize((1500, int(img.height * 1500 / img.width)), Image.LANCZOS)
    img.save(path)
    print("fig:", path.name, img.size, "rasio", round(img.size[0] / img.size[1], 2))


if __name__ == "__main__":
    build(FIG / "gambar_3_3_metode_pengembangan.png")
