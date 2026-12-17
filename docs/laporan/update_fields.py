# -*- coding: utf-8 -*-
"""Buka laporan di Word, perbarui SEMUA field (DAFTAR ISI, daftar tabel/gambar/
lampiran, PAGEREF, SEQ), lalu simpan dan tutup. Dipakai setelah generator build
sehingga nomor halaman & entri daftar akurat. Butuh pywin32 + Word terpasang.
Word sedang dibuka manual?  Program ini menutupnya — pastikan pekerjaan sudah
disimpan atau beri `keep_open=False` agar dibiarkan terbuka.
"""
import os
import sys
import time

import win32com.client

PATH = r"C:\Users\MyBook Hype\Downloads\GearHub\New Proyek\capstone-qc-team\LAPORAN_CAPSTONE_BAB1-5_Sukma_20261206.docx"
KEEP_OPEN = len(sys.argv) > 1 and sys.argv[1] == "--keep-open"

word = win32com.client.DispatchEx("Word.Application")
word.Visible = True
try:
    doc = word.Documents.Open(PATH)
    doc.Repaginate()
    # perbarui semua field beberapa kali (PAGEREF butuh 2 pass agar stabil)
    for _ in range(3):
        for story in range(doc.StoryRanges.Count):
            doc.StoryRanges[story].Fields.Update()
        doc.Fields.Update()
        doc.Repaginate()
    # perbarui ulang DAFTAR ISI dan DAFTAR GAMBAR (TOC \o / \c) dari judul terbaru
    for toc in doc.TablesOfContents:
        toc.Update()
    for tof in doc.TablesOfFigures:
        tof.Update()
    doc.Repaginate()
    doc.Save()
    print("fields updated + saved:", PATH)
finally:
    if not KEEP_OPEN:
        word.Quit()
