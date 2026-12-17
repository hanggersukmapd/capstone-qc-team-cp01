# Ringkasan Sesi 16 Des 2026 — Proposal Penelitian Capstone

Status akhir hari: **proposal dikirim ke dosen pembimbing untuk ACC**. Sisa pekerjaan menunggu pihak luar.

## Dokumen aktif

`proposals/guide_captsone/PROPOSAL_PENELITIAN_HanggerSukmaPrimaDarsono_41522010226_20261216_rev3.docx`

- 40 halaman, 7.481 kata, 8 tabel, 14 gambar, zip bersih
- TOC statis 32 entri: 0 selisih vs halaman aktual
- Daftar Tabel & Daftar Gambar 15 entri: 0 selisih vs caption
- 26-27 entri Daftar Pustaka APA 7, semua tersitasi in-text
- Precheck similarity lokal: body 25/268 = **9.3%** (non-boilerplate tinggal 7 kalimat)
- Sudah di-upload ke Google Drive kampus -> Google Docs, link dikirim ke bu Dhanny via email

### Riwayat versi (jangan dihapus)

| File | Isi |
|---|---|
| `..._20261215_final.docx` | asli sebelum finalisasi |
| `..._20261216.docx` | hasil F1-F3 (hapus kata ganda, gabung 3.2, angka ABSTRACT) |
| `..._20261216_final.docx` | sebelum parafrase putaran 2 (6.826 kata) |
| `..._20261216_rev2.docx` | 35 paragraf diparafrase (7.481 kata) |
| `..._20261216_rev3.docx` | **aktif** — rev2 + perbaikan tabel tanda tangan |

Backup: `BACKUP_PROPOSAL_20261216_0900_SEBELUM_FINALISASI.docx`

## Yang dikerjakan hari ini

1. Parafrase 35 paragraf (BAB I/III/IV) -> body 43.8% jadi 9.3%, BAB II 0%
2. TOC: tambah entri KATA PENGANTAR yang hilang, verifikasi 0 selisih
3. Verifikasi Daftar Tabel/Gambar pakai Word `Information(3)` -> 0 selisih
4. Cek Lampiran 2 -> isinya narasi prosedur 5 langkah, tidak perlu ditambah tabel
5. Perbaiki gelar dosen terpecah 2 baris di halaman persetujuan (rev3):
   lebar tabel jadi selebar area teks, margin sel 1.4 pt, nama 11.5 pt regular
6. Kirim permohonan ACC ke bu Dhanny (Google Docs link, bukan PDF/lampiran)

## Menunggu pihak luar

- **ACC Halaman Persetujuan** dari bu Dhanny + validasi absensi Dosen Pengampu
- **Lisensi Turnitin Draft Coach** dari admin Turnitin UMB
  - Gejala: add-on terpasang, tab Similarity muncul "Turnitin license is required."
  - Kuota 3x masih utuh (0 terpakai)
  - Form "Laporkan masalah" Draft Coach sudah diisi

## Langkah berikutnya (saat ACC turun)

1. Cetak / tanda tangan halaman persetujuan, scan
2. Cek bimbingan di ULT: minimal 5x, semua SUDAH DI CHECK, status BIMBINGAN SELESAI
3. Pastikan judul di ULT sama persis dengan dokumen
4. Daftar Seminar Proposal di ULT: unggah Dokumen Proposal + Halaman Persetujuan
   (lihat `Downloads/Panduan_Sidang_ULT.pdf`)

Catatan: "Pernyataan Similarity Check" belum perlu — itu syarat Sidang Tugas Akhir, bukan seminar proposal.

## Jebakan yang sudah ketemu

- `SequenceMatcher.quick_ratio()` memberi false positive; pakai `ratio()` penuh
- Word COM: pakai `.venv/Scripts/python.exe` + `gencache.EnsureDispatch`, dan tutup WINWORD.EXE
  sebelum menulis file (lockfile `~$...` bikin PermissionError)
- Elemen `w:tblCellMar` harus diletakkan SETELAH `w:tblLayout` di `tblPr`, kalau tidak Word abaikan
- `search_files` untuk `*.docx` sering 0 hasil; pakai `glob` / `os.listdir`
- Google Docs UI user bahasa Indonesia: `Alat`, `Ekstensi`, `Sisipkan`, `Bagikan`
