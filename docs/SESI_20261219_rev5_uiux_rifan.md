PROGRESS SESI 2026-12-19 — update rev4 -> rev5 (revisi Bu Dhanny) + zip UI/UX buat Rifan

STATUS: SELESAI (belum di-commit)

============================================================
A. REV5 PROPOSAL (revisi Bu Dhanny)
============================================================
File jadi:
  proposals/guide_captsone/PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261219_rev5.docx
Generator: tools/make_rev5b.py  (tools/make_rev5.py versi lama, tidak dipakai)

Perubahan rev4 -> rev5:
  1) Tanda merah Bu Dhanny DIHAPUS -> hitam normal (7 paragraf, 8 run C00000).
     Cek paket: C00000 tidak ada lagi. Sisa warna hanya abu placeholder, hitam, putih.
  2) Subbab BARU "1.2 Identifikasi Masalah" (intro + 6 butir, format sama dgn butir
     Perumusan). Subbab lain digeser:
        1.2 Perumusan Masalah  -> 1.3
        1.3 Tujuan Penelitian  -> 1.4
        1.4 Batasan Masalah    -> 1.5
        1.5 Sistematika       -> 1.6
  3) Rujukan silang diperbaiki: "Subbab 1.3" -> "Subbab 1.4" (bab 4).
  4) DAFTAR ISI: baris "1.2 Identifikasi Masalah 2" disisipkan, entri lain digeser.

Isi 6 butir Identifikasi Masalah (semua dari latar/batasan rev4, angka nyata):
  1) keputusan mutu tidak konsisten (manual antaroperator)
  2) alasan keputusan sulit dipahami operator
  3) keputusan model lepas dari konteks proses
  4) keputusan tidak tercatat terstruktur
  5) data citra belum seragam
  6) sebaran kelas timpang (filter_media_over 67 dr 555 NG)

VERIFIKASI:
  - Sudah dijalankan tools/make_rev5b.py -> SAVED
  - Parsing ulang: 0 C00000 tersisa; heading 1.2/1.3/1.4/1.5/1.6 ada (par 118/126/131/137/147);
    TOC par 67-71 benar.

ANGGKA (kunci, utk konfirmasi bu Dhanny):
  920 citra = 555 NG + 365 OK, 1 part (UPPR-CVR / LWR-CVR), 4 kelas D1-D4
  Split 736 latih / 92 validasi / 92 uji. BUKAN 2234/5 kelas (itu rev3 lama).

CATATAN SEBELUM KIRIM KE BU DHANNY:
  - DAFTAR ISI statis (bukan field). Setelah convert ke gdocs, nomor hal cek manual.
  - Paragraf "Uraian latar belakang ... rumusan masalah" di 1.3 sengaja tidak diubah.

============================================================
B. ZIP UI/UX UNTUK RIFAN
============================================================
File jadi: dist/uiux_web_ver2.zip  (18.9 KB)

PENTING: awal tadi salah ambil src/frontend-uiux (prototipe lama, beda isi).
DIGANTI ke app/frontend = UI yang BENAR-BENAR dipakai aplikasi.

Isi zip:
  uiux-web/index.html      5832  kiosk operator
  uiux-web/dashboard.html  8268  dashboard
  uiux-web/styles.css     20104
  uiux-web/app.js         19924  WS /ws, POST /api/detect, /api/dashboard, export
  uiux-web/contract.js     1547  class/severity/warna/label
  uiux-web/README_UNTUK_RIFAN.md  (kontrak backend + cara jalan)

VERIFIKASI (server dijalankan mode demo, PORT 8009):
  /api/health 200 | / 200 | /dashboard 200 | /api/dashboard 200
  /api/taxonomy 200 (4 kelas D1-D4) | POST /api/detect -> {"ok":true,"model":"mock","verdict":"REJECT"}
  Server sudah dimatikan setelah tes.

CATATAN RIFAN:
  - app/frontend = versi terbaru. src/frontend-uiux = prototipe lama, jangan dipakai.
  - Nama part masih placeholder "PLASTIC GEAR A-12" (app/store.py, override PART_NAME).
    Data asli: UPPR-CVR / LWR-CVR, 920 citra.
  - UI TIDAK hitung verdict sendiri; backend kirim, UI render.

============================================================
C. NEXT (usulan, belum dikerjakan)
============================================================
  1) Commit: tools/make_rev5b.py + tools/make_rev5.py + dist/uiux_web_ver2.zip
  2) User convert rev5 -> Google Docs -> ajukan link baru ke bu Dhanny.
  3) Rapikan nama part/istilah/angka di frontend agar sesuai proposal sblm masuk laporan.
