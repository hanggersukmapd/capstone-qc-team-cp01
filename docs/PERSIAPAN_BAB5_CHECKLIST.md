# CHECKLIST LAPORAN CAPSTONE 5 BAB — SUKMA (UI/UX + Olah Data + Bab I–III)

Batas: 15 Des. Baca penuh sebelum kerja. Ceklist tidak dianggap selesai sampai ada angka/bukti nyata, bukan kata-kata.

---

## KONTEKS (jangan lupa)
- Template resmi UMB = **5 BAB**. Bab V (Penutup) cuma Kesimpulan + Rencana TA. DANGKAL, ~1 halaman.
- Yang dinilai berat = **Bab IV** (Perancangan, Implementasi, dan Evaluasi) — di sinilah angka pengujian dibaca.
- Sistem aktual: **DINOv2 + RAG + kiosk**, taksonomi **4 kelas cacat + OK**, scope **1 part** (PART UPPR-CVR LWR-CVR).
- **JANGAN salin narasi TB1/UTS lama** (itu YOLOv8 + Kaggle + Gradio, 12 kelas — sudah usang dan bertentangan dengan sistem yang didemokan).

---

## A. PERSIAPAN ANGKA (PASTIKAN DULU, SEBELUM NULIS)
- [ ] Re-check hasil training model DINO di `models/` — catat ACCURACY, PRECISION, RECALL, F1 per kelas.
- [ ] Catat accuracy verdict model vs inspektur (acuan target ≥ 0.85).
- [ ] Catat jumlah final dataset: 4 kelas NG + OK, satu part.
  - short_shot 92 · flash 161 · filter_media_over 67 · minus_collar 235 = **555 NG**
  - + **365 OK** = **920 gambar**.
- [ ] Konfirmasi `constants.py`, `data.yaml`, `kb.py` sinkron dengan 4+1 kelas (jangan ada sisa 12/5 kelas).
- [ ] Catat metrik performa sistem (latency p95 CPU kalau ada, FPS kalau relevan).

---

## B. NARASI BAB (TUGAS UTAMAMU, Sukma)
- [ ] **Bab I**: Latar belakang, identifikasi masalah, tujuan pengembangan, manfaat, ruang lingkup & batasan, target luaran. → Cek sudah pakai narasi DINO+kiosk, BUKAN YOLOv8.
- [ ] **Bab II**: Landasan teori (DINOv2, RAG, klasifikasi bukan deteksi box), studi terkait, alternatif solusi, solusi yang dipilih (dengan alasan kenapa tinggalkan YOLOv8).
- [ ] **Bab III**: Tahapan pengembangan, metode, data & sumber data, perangkat & teknologi, metode pengujian.

---

## C. BAB IV — IMPLEMENTASI & EVALUASI (yang dinilai berat)
- [ ] Gambaran sistem: kondisi saat ini (inspeksi manual), target produk, gambaran umum kiosk.
- [ ] Analisis kebutuhan: karakteristik pengguna (operator/supervisor/manajer), functional + non-functional requirements.
- [ ] Desain & arsitektur produk (alur, use case, arsitektur, skema data).
- [ ] Implementasi: fitur utama kiosk + SCREENSHOT nyata (jangan placeholder).
- [ ] Pengujian & evaluasi: skenario, hasil, bukti, evaluasi, KETERBATASAN yang ditemukan.
- [ ] Tabel 4.1 hasil pengujian & evaluasi produk (wajib, template minta).

---

## D. BAB V — PENUTUP (mudah, tapi wajib)
- [ ] 5.1 Kesimpulan — simpulkan dari tujuan, permasalahan, implementasi, hasil uji.
- [ ] 5.2 Rencana pengembangan pada Tugas Akhir — WAJIB delta jelas: capstone → TA (fitur baru, metode, perluasan data, uji lebih luas). Jangan sekadar ganti format laporan.
- [ ] Gambar 5.1 rencana pengembangan capstone menuju TA.

---

## E. 3 LUARAN CAPSTONE (jangan lupa yang ketiga)
- [ ] Luaran 1: Produk (kiosk, terdokumentasi, teruji).
- [ ] Luaran 2: Laporan teknis (ini file 5 bab).
- [ ] Luaran 3: **Karya ilmiah awal (artikel)** — bukan ringkasan laporan. Paling sering terlupa.

---

## F. KELENGKAPAN FORMAT
- [ ] Halaman judul, pernyataan karya sendiri, persetujuan, publikasi.
- [ ] Abstrak (200–300 kata, satu paragraf) + abstract Inggris + kata kunci.
- [ ] Kata pengantar, daftar isi, daftar tabel, daftar gambar, daftar lampiran.
- [ ] Daftar Pustaka format APA edisi 7, urut alfabetis, hanging indent 1,27 cm, pakai Mendeley/Zotero.
- [ ] Lampiran (contoh: tabel komposisi dataset, tangkapan layar kiosk).
- [ ] Nomor halaman depan (i, ii, ...) vs isi (1, 2, ...).

---

## G. PAS (MINIMAL HARI) — tolak-ukur untuk tim
- [ ] Dataset + model: final, metrik terkunci → Blokir semua narasi angka.
- [ ] Bab I–III narasi DINO final.
- [ ] Bab IV angka + screenshot + tabel 4.1 lengkap.
- [ ] Bab V + abstrak + daftar pustaka.
- [ ] Review silang (Rifan baca bagian data, Wafiq baca bagian model, dst).
- [ ] Submit sebelum 15 Des (jangan nunggu deadline).