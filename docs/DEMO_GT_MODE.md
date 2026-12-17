# Demo QC Inspeksi — Mode Replay Ground Truth

Panduan menjalankan demo hari ini, sebelum checkpoint model diperbaiki.

## Penting: apa yang demo ini TUNJUKKAN dan TIDAK tunjukkan

| | |
|---|---|
| **Ditunjukkan** | Alur QC lengkap: input part → verdict → rincian cacat → dashboard. Verdict dihitung **rule engine `decide()` yang asli** (sama seperti di laporan). |
| **Tidak ditunjukkan** | Kemampuan **prediksi model**. Label yang dipakai adalah **label QC asli** dari nama folder dataset. |
| **Wajib disebut saat presentasi** | "Label di demo ini label asli dataset, bukan keluaran model. Model sedang diperbaiki." |

Payload API menandai dirinya sendiri: `source: "ground_truth"`, `mock: false`,
`model: "ground_truth"`, dan `confidence_display: null` (UI menampilkan `-`, bukan `100%`).
Data demo dicatat ke store dengan `source="gt_demo"` sehingga bisa disaring dari audit model.

## Menjalankan

```bash
cd "C:/Users/MyBook Hype/Downloads/GearHub/New Proyek/capstone-qc-team"
GT_MODE=1 PORT=8012 .venv/Scripts/python.exe app/server.py
```

Buka <http://127.0.0.1:8012/>. Panel **MODE DEMO** muncul di sidebar kiri.

## Alur demo (3 menit)

1. Pilih kelas **Short Shot** → klik salah satu gambar.
   → Verdict **REJECT**, skor 49, cacat KRITIS, tindakan REWORK/SCRAP.
2. Pilih kelas **Flash** → verdict **REVIEW**, skor 69, cacat MAYOR.
3. Pilih kelas **Filter Media Over** → verdict **REVIEW**, skor 69, cacat MAYOR.
4. Pilih kelas **OK** → verdict **ACCEPT**, skor 100, tanpa cacat.
5. Tutup modal → dashboard kanan ikut bertambah (KPI total, NG rate, trend).

Poin yang bisa disampaikan: kelas cacat berbeda → severity berbeda → **tindakan berbeda**.
Itu inti sistem, dan itu logika asli, bukan angka karangan.

## Hasil terverifikasi (semua 4 kelas + OK)

| Kelas | Verdict | Skor | Severity |
|---|---|---|---|
| short_shot | REJECT | 49 | KRITIS |
| minus_collar | REJECT | 49 | KRITIS |
| flash | REVIEW | 69 | MAYOR |
| filter_media_over | REVIEW | 69 | MAYOR |
| OK | ACCEPT | 100 | — |

## Endpoint

| Method | Path | Fungsi |
|---|---|---|
| GET | `/api/health` | status; `gt_mode`, `mode`, `model_state: not_used_ground_truth` |
| GET | `/api/gt/samples?per_class=3` | sampel per kelas |
| GET | `/api/gt/image/{filename}` | sajikan gambar dataset asli |
| POST | `/api/gt/detect` | `{filename}` atau `{label}` → payload verdict |

## Kalau ditanya "ini modelnya sudah jalan?"

Jawab jujur: **belum**. Checkpoint `models/dinov2_semi_10shot_s42.pt` masih
degenerate (selalu prediksi Background, `boxes=[]`), dan hanya 3 kelas dari 4
(short_shot, flash, minus_collar — filter_media_over belum ada di bobot).
Yang sudah jalan: rule engine, taksonomi, alur kiosk, dashboard. Yang menunggu:
latih ulang 4 kelas (Rifan) + `torch` di venv.

## Kalau mau coba jalur model asli (belum bisa hari ini)

Butuh `torch` (~2,5 GB) + checkpoint 4 kelas yang valid:

```bash
.venv/Scripts/python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
PORT=8013 .venv/Scripts/python.exe app/server.py
```

## Batasan lain yang perlu diketahui

- **RAG belum tersambung** ke `app/server.py`. `sentence_transformers` belum ada,
  jadi hanya BM25 yang jalan, dan `data/knowledge/*.md` masih `<!-- TODO -->`.
- **Bounding box adalah estimasi tampilan** (`area_source: "estimasi_tampilan"`),
  bukan deteksi. Dataset hanya punya label tingkat gambar.
