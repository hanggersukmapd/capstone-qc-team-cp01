PROGRESS SESI 2026-12-19 (lanjutan) — rev5 FIXED, rev6, draft email Bu Dhanny

STATUS: selesei, siap kirim (belum di-commit)

============================================================
A. CEK rev5 "FIXED" (Downloads) + PERBAIKI TOC
============================================================
File asal (dari user, disunting sendiri setelah rev5):
  C:\Users\MyBook Hype\Downloads\PROPOSAL_PENELITIAN_..._rev5 (DPP komen R2) FIXED.docx
File hasil perbaikan:
  C:\Users\MyBook Hype\Downloads\PROPOSAL_PENELITIAN_..._rev5 (DPP komen R2) FIXED - TOC diperbaiki.docx
Skrip: C:\Users\MyBook Hype\AppData\Local\hermes\cache\scratch\fix_toc_rev5fixed_v2.py
       (v1 dihapus; v1 sempat duplikat run -> rusak, jangan dipakai)

Masalah: TOC / DAFTAR TABEL / DAFTAR GAMBAR / DAFTAR LAMPIRAN STATIS (bukan field Word).
Setelah disunting, nomor halaman stale (semua kurang dari yang benar).
Aturan nomor: body section mulai fisik hal 12 dgn PAGE start=1 -> label = fisik - 11.
Front matter (iv..x) sudah benar, tidak diubah.

Perbaikan: 27 entri ISI + 5 tabel + 10 gambar + 2 lampiran.
Contoh koreksi: 1.4 Tujuan 2->3, 1.6 Sistematika 3->4, BAB II 5->6, 2.3 6->8, 2.4 7->9,
BAB III 9->11, 3.7 13->15, BAB IV 15->17, 4.2 23->25, DAFTAR PUSTAKA 25->27,
LAMPIRAN 28->30, Tabel 4.1 22->24, Gambar 4.1 16->18, dst.

VERIFIKASI: export PDF via Word COM (42 hal), cek footer tiap halaman + heading aktual.
Semua cocok. Pagination tidak bergeser.

CATATAN TEKNIS ALAT (buat sesi depan):
  - Word COM: pakai python3 + pywin32 (install: python3 -m pip install pywin32).
  - PDF text: python3 + pymupdf (import pymupdf / fitz).
  - Word script: harap 1 baris satu komentar; win32com Sections(i).Footers(1) (bukan .Footer),
    PageSetup tidak punya PageNumberStyle; pgNumType ada di sectPr XML (w:start).
  - Export PDF: doc.ExportAsFixedFormat(path, 17). Repaginate() bila perlu.

============================================================
B. REV6 (GDRIVE)
============================================================
File: C:\Users\MyBook Hype\Downloads\PROPOSAL_PENELITIAN_..._rev6.docx (42 hal, 7664 kata)
Status: = rev5 FIXED + TOC diperbaiki (sama dengan "TOC diperbaiki.docx").
Diff rev5 FIXED vs rev6: HANYA 40 baris TOC/daftar (angka halaman). Isi naskah identik.
TOC rev6 sudah diverifikasi cocok dengan halaman heading aktual (spot-check 10 entri OK).
Sudah ada di Google Drive.

============================================================
C. DRAFT EMAIL KE BU DHANNY
============================================================
File: docs/EMAIL_KE_BU_DHANNY_REV6.txt
Isi: subjek + salam, link gdocs (PLACEHOLDER — user belum kasih link), ringkasan
perubahan (tanda merah hilang, 1.2 Identifikasi Masalah baru -> penomoran geser,
rujukan silbab 1.4, DIC/daftar tabel/gambar/lampiran diupdate), angka kunci
(920 citra = 555 NG + 365 OK, 1 part, 4 kelas D1-D4, split 736/92/92), penutup.
Tinggal user tempel link GDrive rev6 lalu kirim.

============================================================
D. NEXT (belum dikerjakan)
============================================================
  1) Tempel link gdocs rev6 ke draft email -> kirim ke Bu Dhanny.
  2) Commit (git status masih bersih / belum di-commit semua file rev5-rev6 + skrip).
  3) Kalau naskah diedit lagi dan halaman geser: jalankan ulang fix_toc_rev5fixed_v2.py
     (edit SRC/OUT/angka dalam script).
