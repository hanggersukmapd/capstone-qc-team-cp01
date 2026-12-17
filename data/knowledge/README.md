# Knowledge Base — Cacat Injection Molding

Satu file markdown per kelas cacat. Nama file = `class_name` di `src/shared/constants.py`.

## Aturan format (dipatuhi parser `src/rag/kb.py`)

- Heading level-2 (`## `) = nama seksi. Parser mengambil teks di bawah tiap heading.
- Bullet list (`- `) di bawah seksi = satu unit knowledge (bisa disitasi terpisah).
- Baris pertama setelah heading `## Ringkasan` = ringkasan satu paragraf.
- Placeholder ditandai `<!-- TODO -->`. Halaman yang masih placeholder **tetap diindeks**
  tapi hasil RAG menandai `sumber_belum_lengkap: true` dan tidak mengarang jawaban.
- Atribut tambahan opsional boleh dipakai di bullet: `(proses: holding_pressure)`,
  `(parameter: suhu leleh)`, dsb. Terserah penulis; parser menyimpannya apa adanya.

## Seksi yang direkomendasikan

| Heading | Isi |
|---------|-----|
| `## Ringkasan` | 1 paragraf: apa cacat ini, kenapa terjadi |
| `## Ciri Visual` | Ciri yang bisa dilihat kamera/inspektur |
| `## Penyebab` | Penyebab mesin / mold / material / operator |
| `## Parameter Proses` | Parameter yang perlu dicek/diubah (holding pressure, cooling time, ...) |
| `## Tindakan Korektif` | Apa yang dilakukan **pada produk yang sudah cacat** |
| `## Tindakan Preventif` | Apa yang dicegah agar tidak terulang |
| `## Keputusan` | ACCEPT / REVIEW / REJECT dan alasan (rujuk `docs/defect_taxonomy.md`) |
| `## Referensi` | Sumber (buku, ISO, SOP pabrik) |

## Kelas aktif — 4 cacat (scope 1 part UPPR-CVR LWR-CVR, 17 Des 2026)

File yang diindeks `src/rag/kb.py` (`CLASS_META`):

- short_shot.md (D1, kritis)
- flash.md (D2, mayor)
- filter_media_over.md (D3, mayor)
- minus_collar.md (D4, kritis)

## Arsip — tidak diindeks

Sisa taksonomi draft 12 kelas. File tetap ada di disk sebagai bahan rujukan,
tapi `CLASS_META` tidak memuatnya, jadi tidak masuk hasil retrieval:

- warpage.md, flow_mark.md, silver_streak.md, sink_mark.md, weld_line.md,
  scratch.md, burn_mark.md, color_deviation.md, darkspot.md, foreign_particle.md

`silver_streak` keluar dari taksonomi karena hanya ada di part GRILLE (di luar
scope) dan folder `NG - SILVER` di UPPR-CVR kosong.
