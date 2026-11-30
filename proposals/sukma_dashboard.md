# PROPOSAL 3 — Explainable Quality Control Dashboard: Real-time Inspection, Reporting & Production Analytics

**Penanggung Jawab:** Sukma
**Peran:** Dashboard & UI/UX — tampilan aplikasi dan penyajian hasil inspeksi ke web
**Durasi:** Minggu 3–5 (mulai setelah API Rifan punya `/predict` + `/health`)

---

## 1. Latar Belakang

Deteksi cacat yang akurat tidak bernilai jika hasilnya hanya muncul di terminal atau notebook. Di lantai produksi ada tiga jenis pengguna dengan kebutuhan berbeda:

| Pengguna | Pertanyaan yang harus dijawab dashboard |
|----------|----------------------------------------|
| **Operator** | Gambar ini cacat atau tidak? Apa keputusannya? Di mana cacatnya? |
| **Supervisor** | Berapa reject rate shift ini? Kelas cacat apa yang paling sering? |
| **Manajer / Auditor** | Bagaimana tren kualitas minggu ini? Bisa cetak laporan untuk audit? |

Satu layar tidak bisa melayani ketiganya. Butuh **dashboard multi-view** dengan **explainability** (kenapa produk ditolak) dan **reporting** (bukti untuk audit).

---

## 2. Rumusan Masalah

1. Bagaimana menyajikan hasil deteksi (box, kelas, confidence, luas) dalam bentuk yang **bisa langsung dipahami** operator tanpa training?
2. Bagaimana mengubah ratusan inspeksi per hari menjadi **insight agregat** (reject rate, Pareto cacat, tren)?
3. Bagaimana menghasilkan **laporan audit-ready** (PDF/CSV) tanpa kerja manual?
4. Bagaimana membuat tampilan **menjelaskan** keputusan model (explainable), bukan sekadar memberi label?

---

## 3. Tujuan

1. Dashboard web (Next.js) dengan 5 halaman inti: Inspeksi, Batch, Laporan, Analitik, Pengaturan.
2. Integrasi real-time dengan API Rifan (REST + WebSocket).
3. Explainability panel: alasan keputusan (rules yang terpicu + kontribusi per cacat).
4. Ekspor laporan PDF/CSV dengan branding lini produksi.
5. Responsive (desktop operator, tablet supervisor) + aksesibel (kontras, keyboard).

---

## 4. Ruang Lingkup

**In scope:**
- Web app Next.js 14 (App Router) + TypeScript + Tailwind CSS
- 5 halaman: Inspeksi, Batch, Laporan, Analitik, Pengaturan
- Integrasi REST + WebSocket ke backend Rifan
- Chart: reject rate time-series, Pareto cacat, distribusi severity
- Ekspor PDF (report) + CSV (raw data)
- Dark/light mode, komponen aksesibel

**Out of scope:**
- Training model / inference (milik Rifan)
- Anotasi dataset (milik Wafiq)
- Autentikasi multi-tenant kompleks (cukup login sederhana / mode demo)
- Mobile native app

---

## 5. Stack & Alasan

| Teknologi | Alasan |
|-----------|--------|
| **Next.js 14 (App Router)** | SSR untuk halaman laporan (SEO/print), client component untuk inspeksi interaktif |
| **TypeScript** | Kontrak data dengan API Rifan jadi terverifikasi saat compile |
| **Tailwind CSS** | Cepat bikin UI konsisten, tidak perlu tulis CSS manual |
| **shadcn/ui** | Komponen aksesibel (Radix-based), bisa dikustom |
| **Recharts / Tremor** | Chart deklaratif, ringan, cocok untuk dashboard |
| **TanStack Query (React Query)** | Caching, refetch, loading state untuk API calls |
| **Zod** | Validasi schema response API di runtime |
| **jsPDF + autoTable** atau server-side PDF | Ekspor laporan |

---

## 6. Arsitektur Frontend

```
src/frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx              # Root layout + nav + tema
│   │   ├── page.tsx                # Redirect ke /inspeksi
│   │   ├── inspeksi/page.tsx       # Upload / kamera → hasil deteksi
│   │   ├── batch/page.tsx          # Multi-upload → tabel + ringkasan
│   │   ├── laporan/page.tsx        # Filter + preview + ekspor
│   │   ├── analitik/page.tsx       # Chart tren + Pareto
│   │   └── pengaturan/page.tsx     # Threshold, model info, branding
│   ├── components/
│   │   ├── ui/                     # shadcn primitives
│   │   ├── DetectionCanvas.tsx     # Overlay bounding box di gambar
│   │   ├── VerdictBadge.tsx        # ACCEPT/REVIEW/REJECT dengan warna
│   │   ├── ExplainPanel.tsx        # Alasan keputusan (rules terpicu)
│   │   ├── DefectTable.tsx         # Tabel box: kelas, conf, luas, severity
│   │   ├── StatCard.tsx            # KPI card (yield, reject, total)
│   │   ├── ParetoChart.tsx         # Pareto cacat
│   │   ├── TrendChart.tsx          # Time-series reject rate
│   │   └── FilterBar.tsx           # Filter tanggal/shift/kelas
│   ├── lib/
│   │   ├── api.ts                  # Client API (fetch wrapper + Zod)
│   │   ├── types.ts                # Type dari schema backend
│   │   ├── pdf.ts                  # Generate laporan PDF
│   │   └── format.ts               # Formatter (%, tanggal, angka)
│   └── styles/
│       └── globals.css
├── package.json
└── Dockerfile
```

---

## 7. Desain Halaman

### 7.1 `/inspeksi` — Inspeksi Tunggal (Operator)

**Layout:** 2 kolom (kiri gambar, kanan hasil)

```
┌────────────────────────────────────────────────────────────┐
│  [Upload] [Kamera] [Drag & Drop area]                      │
├────────────────────────────┬───────────────────────────────┤
│                            │  ┌──────────────────────────┐ │
│   ┌──────────────────────┐ │  │  ✅ ACCEPT               │ │
│   │                      │ │  │  Skor mutu: 92/100       │ │
│   │   [GAMBAR + BOX]     │ │  └──────────────────────────┘ │
│   │    ┌────┐            │ │                               │
│   │    │ cacat│          │ │  Explainability:              │
│   │    └────┘            │ │  • 1 cacat minor terdeteksi   │
│   │                      │ │  • coverage 0.4% < 2% (lolos) │
│   └──────────────────────┘ │  • skor 92 ≥ ambang minor 89  │
│                            │                               │
│   [Toggle overlay] [Zoom]  │  Detail box:                  │
│                            │  ┌──────────────────────────┐ │
│                            │  │ Kelas    Conf  Luas  Sev │ │
│                            │  │ flow_mark 0.81 0.4% minor│ │
│                            │  └──────────────────────────┘ │
│                            │  [Simpan laporan] [Ekspor CSV]│
├────────────────────────────┴───────────────────────────────┤
│  ⏱ 42 ms  ·  Model v1.2  ·  640×640                        │
└────────────────────────────────────────────────────────────┘
```

**Fitur kunci:**
- **DetectionCanvas:** SVG overlay di atas gambar, box diberi warna per severity (merah=kritis, oranye=mayor, biru=minor)
- **ExplainPanel:** menampilkan **rules yang terpicu** ("cacat kritis terdeteksi → REJECT"), bukan hanya badge
- **Hover box → highlight baris tabel**, klik baris → zoom ke box
- Loading skeleton + optimistic feedback (tidak ada layar kosong)

### 7.2 `/batch` — Inspeksi Batch (Supervisor)

- Multi-file upload (drag 100+ gambar)
- Progress bar per file
- Tabel ringkasan: nama file, verdict, jumlah cacat, kelas dominan, skor
- Filter cepat: hanya REJECT / REVIEW
- Ringkasan atas: total, accept, review, reject, **yield %**, rata-rata latency
- Tombol "Ekspor semua" → ZIP (CSV + gambar beranotasi)

### 7.3 `/laporan` — Laporan Audit-Ready

- Filter: rentang tanggal, shift, kelas cacat, verdict
- Preview laporan (A4) langsung di browser
- Isi laporan:
  - Header: nama lini, periode, nomor laporan (auto)
  - Ringkasan eksekutif: yield, reject rate, top 3 cacat
  - Tabel inspeksi (dengan gambar thumbnail beranotasi)
  - Kesimpulan & rekomendasi
  - Footer: tanda tangan supervisor + hash verifikasi
- Ekspor: **PDF** (print-ready) dan **CSV** (raw)

### 7.4 `/analitik` — Dashboard Kualitas (Manajer)

- **KPI row:** Yield %, Reject rate, Total inspeksi, Avg latency, Rata-rata skor
- **Trend chart:** reject rate per hari/minggu (line chart), dengan garis target
- **Pareto chart:** kelas cacat terbanyak (bar + cumulative line) → 80/20
- **Heatmap severity:** distribusi kritis/mayor/minor per shift
- **Tabel top defect:** kelas, jumlah, % dari total, tren (↑↓)
- Filter global: periode, lini, model

### 7.5 `/pengaturan` — Kontrol

- Model aktif + versi + metrik (mAP, dari API `/model/info`)
- Threshold keputusan (coverage %, bobot severity) — **read-only + penjelasan**, perubahan via backend
- Branding: logo, nama lini, footer laporan
- Status koneksi API (health check polling)

---

## 8. Explainability (Inti "Explainable QC")

Ini yang membedakan dari dashboard biasa. Setiap keputusan ditampilkan dengan **rantai penalaran**:

```
Keputusan: REJECT
├─ Rule 1: cacat_kritis_terdeteksi = TRUE   → Severity kritis → REJECT
│  └─ Bukti: 1 box "burn_mark" (conf 0.87) di (x=312, y=190)
├─ Rule 2: coverage = 3.2% ≥ 2.0%           → juga memicu REJECT
│  └─ Bukti: total area cacat 1.312 px dari 40.960 px
└─ Skor mutu: 18/100 (cap untuk REJECT = 49)
   ├─ Penalti severity: 12.0 × 0.87 = 10.44
   └─ Penalti coverage: min(3.2 × 4, 30) = 12.8
```

Implementasi: komponen `ExplainPanel` menerima `stats` + `boxes` dari API, menurunkannya menjadi daftar rule yang terpicu. Semua angka **berasal dari API**, tidak dihitung ulang di frontend (single source of truth).

**Fase lanjut:** SHAP untuk model tabular (jika XGBoost ditambahkan) atau Grad-CAM untuk menjelaskan area gambar mana yang memicu deteksi → ditampilkan sebagai heatmap overlay.

---

## 9. UX Principles yang Dipegang

1. **Tidak ada state kosong tanpa petunjuk** — setiap layar kosong punya CTA jelas
2. **Warna = makna konsisten** — hijau ACCEPT, kuning/oranye REVIEW, merah REJECT (selalu sama di semua halaman)
3. **Angka selalu berkonteks** — "reject 12%" disertai "vs kemarin 9%"
4. **Satu klik ke bukti** — dari angka agregat bisa drill-down ke inspeksi individual
5. **Print-friendly** — halaman laporan tetap rapi saat di-print (CSS @media print)
6. **Keyboard navigable** — operator bisa kerja tanpa mouse
7. **Responsif** — operator desktop (1920), supervisor tablet (1024)

---

## 10. Deliverable

| # | Deliverable | Lokasi | Kriteria Selesai |
|---|-------------|--------|------------------|
| 1 | App Next.js | `src/frontend/` | 5 halaman jalan, `npm run build` sukses |
| 2 | Komponen deteksi | `components/DetectionCanvas.tsx` | Overlay akurat (box match posisi) |
| 3 | Panel explainability | `components/ExplainPanel.tsx` | Menampilkan rule terpicu + angka dari API |
| 4 | Chart analitik | `components/{Pareto,Trend}Chart.tsx` | Data dari API, responsif |
| 5 | Ekspor PDF/CSV | `lib/pdf.ts` | Laporan A4 rapi, CSV valid |
| 6 | Integrasi API | `lib/api.ts` | Semua endpoint Rifan terpakai + error handling |
| 7 | Dockerfile | `src/frontend/Dockerfile` | Image jalan, env API configurable |
| 8 | Panduan UI | `docs/ui_guide.md` | Screenshot tiap halaman + alur kerja |

---

## 11. Timeline

| Minggu | Aktivitas | Output |
|--------|-----------|--------|
| 3 (hari 5–7) | Setup Next.js, design token, komponen dasar | Skeleton app + halaman kosong |
| 4 (hari 1–2) | `/inspeksi` + DetectionCanvas + integrasi `/predict` | Inspeksi tunggal jalan |
| 4 (hari 3) | `/batch` + tabel + ringkasan | Batch jalan |
| 4 (hari 4–5) | ExplainPanel + VerdictBadge | Explainability tampil |
| 4 (hari 6–7) | `/analitik` chart + KPI | Analitik jalan |
| 5 (hari 1–2) | `/laporan` + ekspor PDF/CSV | Laporan bisa dicetak |
| 5 (hari 3) | `/pengaturan` + polish + aksesibilitas | Semua halaman final |
| 5 (hari 4–5) | E2E test dengan Docker Compose, fix bug | **Dashboard siap demo** ✅ |

---

## 12. Risiko & Mitigasi

| Risiko | Dampak | Mitigasi |
|--------|--------|----------|
| API Rifan telat / berubah | Dashboard blokir | Kontrak schema disepakati awal (`src/shared/schemas.py`), mock server (MSW) untuk develop paralel |
| Gambar besar → render lambat | UX buruk | Thumbnail server-side, lazy load, canvas bukan `<img>` besar |
| Data tidak ada (belum ada inspeksi) | Halaman analitik kosong | Seed data + empty state informatif |
| Scope creep (mau fitur terus) | Tidak selesai | Kunci 5 halaman inti, fitur tambahan masuk backlog |
| Print PDF berantakan | Laporan tidak layak audit | CSS @media print khusus, test print di Chrome |
| Beda persepsi warna severity | Salah paham operator | Warna + ikon + teks (jangan warna saja — aksesibilitas) |

---

## 13. Metrik Keberhasilan

1. Semua 5 halaman fungsional dan terintegrasi API nyata (bukan mock)
2. `npm run build` sukses, Lighthouse performance ≥ 80
3. Waktu generate laporan PDF < 3 detik untuk 100 inspeksi
4. ExplainPanel menampilkan rule yang terpicu untuk 100% keputusan
5. Zero console error di flow utama (inspeksi → batch → laporan)
6. Demo end-to-end: upload gambar → hasil → laporan PDF dalam < 1 menit

---

## 14. Kontribusi terhadap Sistem Keseluruhan

- **Input dari Rifan:** REST/WS API + schema response
- **Input dari Wafiq:** daftar kelas + severity (untuk warna, ikon, label)
- **Output ke pengguna:** satu-satunya antarmuka yang dilihat operator, supervisor, manajer
- **Output ke tim:** bukti visual untuk demo & sidang — dashboard adalah **wajah project**

Tanpa dashboard, model dan dataset tidak terlihat oleh dosen/penguji. Ini pekerjaan yang mengubah "teknis" menjadi "produk".

---

## 15. Referensi

Status verifikasi: lihat `proposals/referensi_terverifikasi.md`.

- **ISO 9001:2026** — *Quality management systems — Requirements* (edisi 2015 sudah withdrawn, ganti 2026; terbit 16 Sep 2026) — dasar dokumentasi & rekaman mutu untuk format laporan audit-ready
- **ISO 20457:2026** — *Plastics moulded parts — Tolerances and acceptance conditions* (edisi 2018 withdrawn) — dasar OK vs cacat di tampilan inspeksi
- W3C WCAG 2.1 — Contrast & keyboard accessibility
- Few, S. (2012). *Show Me the Numbers: Designing Tables and Graphs to Enlighten* (2nd ed.). Analytics Press — desain tabel & grafik dashboard
- Tufte, E. R. (2001). *The Visual Display of Quantitative Information* (2nd ed.). Graphics Press — data-ink ratio
- Chen, T., & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. *ACM SIGKDD '16*, 785–794. doi:10.1145/2939672.2939785 — komponen keputusan/analitik
- Lewis, P. et al. (2021). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. arXiv:2005.11401 — dasar penjelasan (explainability) berbasis retrieval
- Cormack, G. V. et al. (2009). Reciprocal Rank Fusion. *SIGIR '09*, 758–759. doi:10.1145/1571941.1572114 — hybrid search di balik panel penjelasan
