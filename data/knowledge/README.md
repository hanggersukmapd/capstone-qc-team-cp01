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

## Daftar file (12 kelas)

- short_shot.md (D1, kritis)
- flash.md (D2, mayor)
- warpage.md (D3, mayor)
- flow_mark.md (S1, minor)
- silver_streak.md (S2, minor)
- sink_mark.md (S3, minor)
- weld_line.md (S4, minor)
- scratch.md (S5, minor)
- burn_mark.md (M1, kritis)
- color_deviation.md (M2, mayor)
- darkspot.md (C1, mayor)
- foreign_particle.md (C2, kritis)
