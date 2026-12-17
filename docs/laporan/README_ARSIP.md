# docs/laporan/ — ARSIP generator laporan lama

Semua skrip di folder ini membangun **dokumen lama** (scope 2 part, 5 kelas,
2.234 citra) dan menulis ke root project:

- `build_laporan.py` -> `LAPORAN_CAPSTONE_BAB1-5_Sukma_20261206.docx`
  (sudah dipindah ke `docs/arsip/`; **jangan** dijalankan lagi)
- `build_bab2_3.py`, `build_frontmatter.py`, `build_figures*.py` — angka 2.234 / 989 / 1.245
- `build_figures_dhany.py` — wireframe dashboard "TOTAL HARI INI 2.234"
- `revise_dhany.py`, `revise_4poin.py`, `rebuild_proposal_4bab*.py` — merevisi
  `PROPOSAL_..._20261215.docx`, bukan rev4

**Dokumen hidup sekarang:**
- `proposals/guide_captsone/PROPOSAL_PENELITIAN_..._20261217_rev4.docx` (1 part, 4 kelas, 920 citra)
- `docs/PANDUAN_DEMO_PER_ANGGOTA_20261217.docx`
- sumber angka: `docs/FAKTA_PROJECT.md`, `docs/defect_taxonomy.md`
- gerbang: `python tools/audit/check_facts.py` (harus exit 0)
