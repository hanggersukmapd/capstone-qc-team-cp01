"""Satu file test untuk pipeline Tahap 3. Jalankan: python tests/test_rag.py

Tidak butuh Ollama atau torch: KB uji dibuat di direktori sementara lewat KB_DIR,
sehingga knowledge asli (data/knowledge) tidak perlu diisi dulu.
"""

from __future__ import annotations
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

# --- Fixture KB sementara -------------------------------------------------
TMP = Path(tempfile.mkdtemp(prefix="kb_test_"))
FIXTURE = """# short_shot (D1)

- Kategori: Dimensional
- Severity: kritis

## Ringkasan

Bagian produk tidak terisi penuh karena material membeku sebelum rongga penuh.

## Ciri Visual

- Tepi produk tumpul atau bolong, kontur tidak mengikuti bentuk mold

## Penyebab

- Tekanan injeksi terlalu rendah sehingga rongga tidak terisi
- Suhu leleh terlalu rendah membuat viskositas material tinggi
- Venting mold tersumbat sehingga udara menahan aliran

## Parameter Proses

- Naikkan holding pressure bertahap 5% per percobaan
- Naikkan suhu barrel 5-10 derajat celsius di zona depan

## Tindakan Korektif

- Produk short shot dikategorikan reject, tidak boleh masuk packing
- Simpan sebagai sampel NG untuk analisis proses shift

## Tindakan Preventif

- Cek kebersihan venting setiap ganti mold
- Catat trend holding pressure per batch di log proses

## Referensi

- SOP internal QC lini injection molding
"""
# salin fixture untuk short_shot; kelas lain pakai file placeholder asli repo
(TMP / "short_shot.md").write_text(FIXTURE, encoding="utf-8")
REAL_KB = ROOT / "data" / "knowledge"
for src in REAL_KB.glob("*.md"):
    if src.name != "short_shot.md" and src.name != "README.md":
        (TMP / src.name).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
os.environ["KB_DIR"] = str(TMP)
os.environ["RAG_DENSE"] = "0"
os.environ["OLLAMA_URL"] = "http://127.0.0.1:1"  # pasti gagal → uji fallback

from shared.constants import decide                      # noqa: E402
from rag.kb import load_all_knowledge, kb_coverage, parse_knowledge_file  # noqa: E402
from rag.hybrid import HybridSearcher                    # noqa: E402
from rag.rag import build_inspection_report              # noqa: E402

# --- 1. Parser: front matter tidak jadi chunk -----------------------------
chunks = parse_knowledge_file("short_shot")
assert len(chunks) == 12, [c.section for c in chunks]
assert {c.section for c in chunks} == {"Ringkasan", "Ciri Visual", "Penyebab",
                                       "Parameter Proses", "Tindakan Korektif",
                                       "Tindakan Preventif", "Referensi"}
assert not any("Kategori:" in c.text for c in chunks), "front matter bocor jadi chunk"
assert all(not c.meta["sumber_belum_lengkap"] for c in chunks), "fixture dianggap placeholder"

# --- 2. Kelas tanpa file -> chunk placeholder, bukan hilang --------------
cov = kb_coverage()
assert cov["short_shot"]["terisi"] > 0
assert cov["minus_collar"]["terisi"] == 0, "kelas kosong harus 0 terisi"

allc = load_all_knowledge()
from rag.kb import CLASS_META
assert len(allc) == 12 + (len(CLASS_META) - 1) * 8, \
    f"12 fixture + {len(CLASS_META)-1} kelas x 8 placeholder, dapat {len(allc)}"

# --- 3. Hybrid search: isi nyata menang atas placeholder ----------------
hs = HybridSearcher(use_dense=False)
hits = hs.search("short shot tekanan injeksi rendah penyebab", top_k=5)
assert hits, "tidak ada hasil"
assert hits[0]["class_name"] == "short_shot", hits[0]
assert "tekanan injeksi" in " ".join(h["text"].lower() for h in hits), hits
assert not any(h["meta"].get("sumber_belum_lengkap") for h in hits[:3]), \
    "placeholder mendahului isi nyata"

# --- 4. Filter kelas -----------------------------------------------------
only = hs.search("tekanan injeksi", top_k=5, class_filter="flash")
assert all(h["class_name"] == "flash" for h in only)

# --- 5. Verdict rule engine (kontrak taksonomi) -------------------------
v_reject = decide([{"class_name": "short_shot", "confidence": 0.8, "area_pct": 1.0}])
assert v_reject["verdict"] == "REJECT" and v_reject["score"] <= 49, v_reject
v_accept = decide([{"class_name": "silver_streak", "confidence": 0.3, "area_pct": 0.2}])
assert v_accept["verdict"] == "ACCEPT", v_accept

# --- 6. Laporan RAG tanpa LLM: jujur, tidak mengarang -------------------
boxes = [{"class_name": "short_shot", "confidence": 0.8, "area_pct": 1.0},
         {"class_name": "minus_collar", "confidence": 0.7, "area_pct": 0.4}]
rep = build_inspection_report(boxes, decide(boxes))

assert rep["llm_status"] == "unavailable", rep["llm"]
assert rep["search"]["mode"] == "lexical_only"
assert rep["verdict"]["verdict"] == "REJECT"

ss = next(c for c in rep["cacat"] if c["class_name"] == "short_shot")
assert any("tekanan injeksi" in x.lower() for x in ss["penyebab"]), ss
assert any("holding pressure" in x.lower() for x in ss["parameter_proses"]), ss
assert any("packing" in x.lower() for x in ss["tindakan_korektif"]), ss

# kelas tanpa knowledge -> wajib masuk perlu_konfirmasi, bukan dikarang
assert rep["sumber_belum_lengkap"] is True
q = " ".join(x["pertanyaan"].lower() for x in rep["perlu_konfirmasi"])
assert "minus_collar" in q, rep["perlu_konfirmasi"]
assert all(not c["penyebab"] for c in rep["cacat"] if c["class_name"] == "minus_collar"), \
    "kelas kosong tidak boleh punya penyebab karangan"

# sitasi tersedia untuk diaudit
assert rep["sitasi"] and all({"class_name", "section", "text"} <= set(s) for s in rep["sitasi"])

print("tests/test_rag.py — semua assert lulus")
print(f"  chunks total: {len(allc)} | hits: {len(hits)} | mode: {rep['search']['mode']}")
print(f"  verdict: {rep['verdict']['verdict']} skor {rep['verdict']['score']}")
print(f"  perlu_konfirmasi: {len(rep['perlu_konfirmasi'])}")