# UI/UX Dashboard QC Inspeksi

Layout dashboard inspeksi plastik real-time untuk layar sentuh kiosk
(camera samping produk, continuous detection).

## Struktur

| File | Fungsi |
|------|--------|
| `index.html` | Markup: header, panel kamera, kartu statistik, LAST NG, kontrol, modal KETERANGAN |
| `styles.css` | Tema navy/cyan, grid 2 kolom (kamera ~65% + side 400px), besar touch-first |
| `app.js` | State + interaksi: kamera getUserMedia, simulasi deteksi, modal, jam berjalan |

## Cara Jalan

```bash
# Opsi 1: buka langsung
start src\frontend-uiux\index.html

# Opsi 2: local server (butuh untuk getUserMedia di http)
python -m http.server 8000
# buka http://localhost:8000/src/frontend-uiux/
```

> Kamera (`getUserMedia`) hanya jalan di `https://` atau `localhost`.
> Buka via `python -m http.server` / `npx serve` — jangan langsung `file://`
> kalau mau kamera aktif.

## Integrasi Nanti (Rifan)

Deteksi saat ini disimulasikan di `simulate()` (app.js). Ganti dengan:
- WebSocket ke FastAPI `/ws/predict` (Rifan)
- Kirim frame kamera tiap interval, terima `{verdict, confidence, defects[]}`
- Setiap defect: `{cls, area, sev, box:{x,y,w,h}}`

Kamu tidak perlu ubah HTML/CSS — cukup isi `state.current` dari
hasil WebSocket, lalu panggil `renderDetection()`.
