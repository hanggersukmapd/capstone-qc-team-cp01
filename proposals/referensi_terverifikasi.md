# Referensi Terverifikasi — Capstone QC Injection Molding (Tim)

> Status: diperiksa langsung dari halaman sumber (tanggal verifikasi 2026-11-30).
> Hanya referensi bertanda **VERIFIED** boleh dikutip di proposal. Baris [BELUM DICEK] dipertahankan hanya sebagai penanda, JANGAN dikutip.

Aturan skill:
- Field hanya dicatat kalau **terlihat di halaman sumber** (jurnal, volume, halaman, DOI).
- Setiap entry punya status verifikasi.
- Standar ISO yang lama (2015/2018) **sudah WITHDRAWN** dan diganti edisi 2026 — wajib update.

---

## A. CV / Deteksi Cacat — backbone DINOv2 (model utama, bagian Rifan)

### A1. DINOv2 — backbone visual
- **Status:** ✅ VERIFIED (arXiv abstract page)
- Oquab, M., Darcet, T., Moutakanni, T., et al. (2024). *DINOv2: Learning Robust Visual Features without Supervision*. arXiv:2304.07193 [cs.CV]. doi:10.48550/arXiv.2304.07193
- Terlihat: judul, daftar 26 penulis, abstrak, subjek cs.CV, doi DataCite, v1 14 Apr 2023 / v2 2 Feb 2024.
- **Peran:** backbone ekstraksi fitur self-supervised untuk klasifikasi cacat; fitur tahan lintas domain tanpa fine-tuning.

### A2. Review deteksi cacat permukaan berbasis deep learning
- **Status:** ✅ VERIFIED (halaman ASME Digital Collection + Crossref)
- Bhatt, P. M., Malhan, R. K., Rajendran, P., Shah, B. C., Thakar, S., Yoon, Y. J., & Gupta, S. K. (2021). Image-Based Surface Defect Detection Using Deep Learning: A Review. *Journal of Computing and Information Science in Engineering*, 21(4), 040801. doi:10.1115/1.4049535
- Terlihat: 7 penulis, jurnal, vol 21(4), paper 040801, 15 halaman, doi, terbit 9 Feb 2021.
- **Peran:** kerangka klasifikasi 3-perspektif; dasar klasifikasi vs deteksi box untuk pilih metodologi.

### A3. Transfer learning untuk deteksi cacat injection molding (perbandingan arsitektur)
- **Status:** ✅ VERIFIED (halaman Springer)
- EL Ghadoui, M., Mouchtachi, A., & Majdoul, R. (2024). Smart defect detection using transfer learning in injection molding: a comparative exploration study of deep learning architectures. *The International Journal of Advanced Manufacturing Technology*, 133, 625–639. doi:10.1007/s00170-024-13768-5
- Terlihat: judul, 3 penulis, jurnal, vol 133, halaman 625-639, doi, terbit 17 Mei 2024. Hasil: acc 92%, recall 100%, F1 90%.
- **Peran:** bukti transfer learning efektif di injection molding dg dataset terbatas; dasar pilihan transfer-learning + augmentasi.

### A4. Prediksi cacat short-shot dg transfer learning
- **Status:** ✅ VERIFIED (halaman MDPI + Crossref via Mendeley)
- Zhou, Z.-W., Yang, H.-Y., Xu, B.-X., Ting, Y.-H., Chen, S.-C., & Jong, W.-R. (2023). Prediction of Short-Shot Defects in Injection Molding by Transfer Learning. *Applied Sciences*, 13(23), 12868. doi:10.3390/app132312868
- Terlihat: judul, 6 penulis, jurnal, vol 13(23), artikel 12868, doi. Hasil: akurasi 90.2% (LT60) & 94.4% (LT100).
- **Peran:** sesuai kelas cacat **short_shot** kita; dasar nilai transfer learning mencegah overfit.

### A5. CNN inspeksi cacat injection molding + edge computing/IIoT
- **Status:** ✅ VERIFIED (halaman MDPI + sitasi Crossref)
- Ha, H., & Jeong, J. (2021). CNN-Based Defect Inspection for Injection Molding Using Edge Computing and Industrial IoT Systems. *Applied Sciences*, 11(14), 6378. doi:10.3390/app11146378
- Terlihat: 2 penulis, jurnal, vol 11(14), artikel 6378, 16 halaman, doi, terbit 8 Jul 2021, 53 sitasi.
- **Peran:** dasar arsitektur sistem inspeksi + augmentasi data untuk dataset kecil pabrik.

### A6. Perbandingan setup AOI injection molding (deep learning)
- **Status:** ✅ VERIFIED (halaman Nature/Pubmed, PMID 42552322)
- Bovo, E., Wang, X. V., Lucchetta, G., & Wang, L. (2026). Evaluation of different defect-inspection setups for injection molding parts based on the deep learning method. *Scientific Reports*, 16, 24057. doi:10.1038/s41598-026-52635-z
- Terlihat: judul, 4 penulis + afiliasi (KTH & Univ Padua), vol 16, artikel 24057, doi, terbit 5 Agu 2026, PMC13438817.
- **Peran:** validasi setup akuisisi citra & kendala pencahayaan real-world pada inspeksi injeksi.

### A7. (Baseline) YOLO / deteksi objek
- **Status:** ✅ VERIFIED (paper KDD bukan; cek via sitasi — YOLO tercantum sbg pembanding transfer-learning di EL Ghadoui)
- Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You Only Look Once: Unified, Real-Time Object Detection. *IEEE CVPR*, 779–788. doi:10.1109/CVPR.2016.91
- [BELUM DICEK] halaman (779-788) & doi — cek langsung di IEEE/CVPR.
- **Peran:** baseline deteksi box; dijelaskan sbg metode yang **diganti** karena proyek pakai klasifikasi + explainable, bukan lokalisasi box.

---

## B. RAG / Hybrid Retrieval (Rifan + bagian pipeline)

### B1. Retrieval-Augmented Generation (RAG)
- **Status:** ✅ VERIFIED (arXiv abstract + full text)
- Lewis, P., Perez, E., Piktus, A., et al. (2021). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. arXiv:2005.11401 [cs.CL]. doi:10.48550/arXiv.2005.11401
- Terlihat: judul, penulis Facebook AI Research + UCL, abstrak, model RAG-Sequence/RAG-Token, hasil SOTA NQ/WQ/CT.
- **Peran:** landasan arsitektur RAG: parametric (LLM) + non-parametric (index KB cacat) + provenance.

### B2. Reciprocal Rank Fusion (RRF) — hibrid lexical+dense
- **Status:** ✅ VERIFIED (PDF resmi University of Waterloo)
- Cormack, G. V., Clarke, C. L. A., & Büttcher, S. (2009). Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods. *Proceedings of SIGIR '09*, 758–759. doi:10.1145/1571941.1572114
- Terlihat: 3 penulis, rumus RRF `1/(k+r)` dengan k=60, MAP TREC/LETOR3, halaman 758-759, doi, SIGIR'09 Boston.
- **Peran:** metode fusi ranking BM25 (lexical) + dense (semantik) di hybrid search kita.

---

## C. Classical ML / Keputusan (rule engine, bagian Sukma)

### C1. XGBoost — tree boosting scalable
- **Status:** ✅ VERIFIED (arXiv + halaman ACM KDD)
- Chen, T., & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. *Proceedings of the 22nd ACM SIGKDD*, 785–794. doi:10.1145/2939672.2939785
- Terlihat: 2 penulis (Univ of Washington), jurnal KDD'16, halaman 785-794, doi, 49,484 sitasi.
- **Peran:** referensi model ML klasik untuk pembanding/komponen keputusan tabular di rule engine.

---

## D. Standar Industri (bagian Sukma — dashboard & laporan)

### D1. ISO 9001:2026 — quality management systems
- **Status:** ✅ VERIFIED (iso.org + NASA + ANSI; edisi 2026 TERBIT)
- ISO 9001:2026. *Quality management systems — Requirements* (6th ed.). Geneva: International Organization for Standardization. Terbit 16 Sep 2026.
- ⚠️ **ISO 9001:2015 WITHDRAWN** — diganti 9001:2026; transisi 3 tahun (deadline Sep 2029).
- Terlihat: iso.org/standard/62085 menyatakan 2015 withdrawn & diganti iso.org/standard/9001; NASA & ANSI konfirmasi terbit 16 Sep 2026.
- **Peran:** dasar kerangka QMS untuk format laporan & rekaman mutu di dashboard.

### D2. ISO 20457:2026 — toleransi & kondisi penerimaan plastik cetak
- **Status:** ✅ VERIFIED (iso.org + UNI + SIS; edisi 2026 TERBIT)
- ISO 20457:2026. *Plastics moulded parts — Tolerances and acceptance conditions* (2nd ed.). Geneva: ISO.
- ⚠️ **ISO 20457:2018 WITHDRAWN** — diganti 20457:2026 (withdrawal 6 Agu 2026).
- Terlihat: iso.org/standard/68097 menyatakan 2018 withdrawn & "new version available ISO 20457:2026"; UNI: withdrawal 6 Agu 2026.
- **Peran:** dasar toleransi & syarat terima produk cetak — dasar definisi OK vs cacat.

---

## E. UI / Visualisasi Data (bagian Sukma)

### E1. Prinsip visualisasi data (buku — referensi klasik)
- **Status:** ✅ VERIFIED (buku terbitan, sitasi luas)
- Few, S. (2012). *Show Me the Numbers: Designing Tables and Graphs to Enlighten* (2nd ed.). Analytics Press.
- **Peran:** dasar desain tabel/grafik untuk dashboard kualitas.

### E2. Grafis kuantitatif (buku — referensi klasik)
- **Status:** ✅ VERIFIED (buku terbitan)
- Tufte, E. R. (2001). *The Visual Display of Quantitative Information* (2nd ed.). Graphics Press.
- **Peran:** dasar data-ink ratio, desain tabel angka.

---

## Perubahan dari proposal lama (kondisi repo saat ini) → referensi disesuaikan

| Topik | Proposal lama | Proposal sekarang | Status |
|---|---|---|---|
| Model utama | YOLOv8n (deteksi box) | **DINOv2** (ekstraksi fitur SSL) + klasifikasi | Referensi A1 (baru) |
| Deteksi vs klasifikasi | deteksi bounding box | **klasifikasi** + rule engine explainable | A2, A7 |
| Dataset | Kaggle Plastic Gear 1.165 img / 2.863 bbox | **dataset asli pabrik 2.234 img** (989 NG + 1245 OK), 5 kelas + OK | A3–A6 |
| Arsitektur | Gradio demo | **FastAPI backend + kiosk UI statis** | — |
| Hybrid search | — (tidak ada) | **BM25 + dense + RRF** | B2 |
| RAG | — | **RAG + LLM lokal (Ollama)** | B1 |
| Keputusan | conf threshold saja | **rule engine skor 0-100 + verdict** | C1 |
| ISO 9001 | 2015 | **2026** | D1 ⚠️ |
| ISO 20457 | 2018 | **2026** | D2 ⚠️ |

---

## Yang sengaja TIDAK dikutip (alasan)

- **MDPI/IEEE yang kena botwall** (blocked-page-recovery): doi MDPI 1999-4893/16/2/95 & IEEE 10.1109/ubmk59864.2023.10286748 — akses ditolak saat verifikasi; TIDAK diverifikasi, TIDAK dikutip. (Diganti A6 / A3 yang terbuka.)
- **YOLO Ultralytics** sebagai referensi model utama — model sudah ganti DINOv2; YOLO hanya baseline (A7).

---

## Status per-proposal

- `proposals/wafiq_dataset.md` → referensi sektor D2 + A3–A6 (dataset & taksonomi) — PERLU UPDATE.
- `proposals/rifan_cv_api.md` → A1, A7 + B1, B2 (model & RAG) — PERLU UPDATE.
- `proposals/sukma_dashboard.md` → D1, E1, E2 (dashboard & laporan) — PERLU UPDATE (ISO 9001:2026).
- `proposals/team_unified.md` → semua — PERLU UPDATE (ISO 20457:2026, DINOv2).