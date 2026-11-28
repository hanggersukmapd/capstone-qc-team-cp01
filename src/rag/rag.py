"""Tahap 3 — laporan inspeksi cacat berbasis RAG (Ollama lokal).

Alur: query dibangun dari hasil deteksi → hybrid search (BM25 + dense) →
konteks terpilih → LLM lokal (Ollama, format JSON) → laporan terstruktur.

Prinsip anti-halusinasi:
- LLM hanya boleh memakai konteks yang diberikan.
- Informasi yang tidak ada di knowledge base masuk `perlu_konfirmasi`
  (pertanyaan untuk operator/engineer), bukan dikarang.
- Jika Ollama tidak tersedia, laporan dibangun deterministik dari hasil
  retrieval dan `llm_status` = "unavailable" — tidak ada teks palsu.
"""

from __future__ import annotations
import json
import os
from typing import Dict, List, Optional

import httpx

from .hybrid import HybridSearcher
from .kb import CLASS_META

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2:3b")
OLLAMA_TIMEOUT = float(os.environ.get("OLLAMA_TIMEOUT", "90"))

SECTION_ORDER = ["Ringkasan", "Ciri Visual", "Penyebab", "Parameter Proses",
                 "Tindakan Korektif", "Tindakan Preventif", "Keputusan", "Referensi"]

SYSTEM_PROMPT = """Anda asisten quality control injection molding untuk operator lantai produksi.
Tugas: susun LAPORAN INSPEKSI untuk cacat yang terdeteksi, HANYA berdasarkan KONTEKS.

Aturan wajib:
1. Jangan menambah pengetahuan di luar KONTEKS. Jika informasi tidak ada, jangan diisi.
2. Informasi yang hilang atau ambigu WAJIB masuk ke "perlu_konfirmasi" sebagai pertanyaan
   spesifik yang bisa dijawab operator/technician (mis. "Suhu leleh aktual berapa °C?").
3. Bahasa Indonesia, ringkas, kalimat perintah untuk tindakan.
4. Balas HANYA JSON valid, tanpa markdown, sesuai skema:
{
  "ringkasan": string,
  "cacat": [
    {"class_name": string,
     "penyebab": [string],
     "parameter_proses": [string],
     "tindakan_korektif": [string],
     "tindakan_preventif": [string]}
  ],
  "catatan_operator": string,
  "perlu_konfirmasi": [{"pertanyaan": string, "alasan": string}],
  "sumber_belum_lengkap": boolean
}"""


def _build_query(boxes: List[Dict]) -> str:
    parts = []
    for b in boxes:
        parts.append(f"{b['class_name']} {CLASS_META.get(b['class_name'], {}).get('kategori', '')} "
                     f"severity {b.get('severity', '')}")
    parts.append("penyebab tindakan korektif preventif parameter proses")
    return " | ".join(parts)


def _context_block(hits: List[Dict]) -> str:
    lines = []
    for i, h in enumerate(hits, start=1):
        lines.append(f"[{i}] ({h['class_name']} / {h['section']}) {h['text']}")
    return "\n".join(lines)


def ollama_status() -> Dict:
    try:
        r = httpx.get(f"{OLLAMA_URL}/api/tags", timeout=3.0)
        r.raise_for_status()
        models = [m.get("name") for m in r.json().get("models", [])]
        return {"available": True, "url": OLLAMA_URL, "model": OLLAMA_MODEL,
                "model_present": any(m.split(":")[0] == OLLAMA_MODEL.split(":")[0] for m in models),
                "models": models}
    except Exception as e:
        return {"available": False, "url": OLLAMA_URL, "model": OLLAMA_MODEL,
                "error": f"{type(e).__name__}: {e}"}


def _call_ollama(boxes: List[Dict], hits: List[Dict], verdict: Dict) -> Dict:
    user = (
        "HASIL DETEKSI:\n"
        + json.dumps(boxes, ensure_ascii=False)
        + f"\n\nVERDICT RULE ENGINE: {verdict.get('verdict')} — {verdict.get('detail')}"
        + f"\nSKOR: {verdict.get('score')}/100, coverage: {verdict.get('coverage_pct')}%"
        + "\n\nKONTEKS (satu-satunya sumber yang boleh dipakai):\n"
        + _context_block(hits)
        + "\n\nSusun laporan JSON sekarang."
    )
    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.1},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user},
        ],
    }
    r = httpx.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=OLLAMA_TIMEOUT)
    r.raise_for_status()
    return json.loads(r.json()["message"]["content"])


def _fallback_report(boxes: List[Dict], hits: List[Dict], verdict: Dict,
                     reason: str) -> Dict:
    """Laporan deterministik dari retrieval, tanpa LLM. Tidak mengarang apa pun."""
    by_class: Dict[str, Dict] = {}
    for h in hits:
        if h.get("meta", {}).get("sumber_belum_lengkap"):
            continue
        entry = by_class.setdefault(h["class_name"], {
            "class_name": h["class_name"], "penyebab": [], "parameter_proses": [],
            "tindakan_korektif": [], "tindakan_preventif": []})
        key = {"Penyebab": "penyebab", "Parameter Proses": "parameter_proses",
               "Tindakan Korektif": "tindakan_korektif",
               "Tindakan Preventif": "tindakan_preventif"}.get(h["section"])
        if key and h["text"] not in entry[key]:
            entry[key].append(h["text"])

    kelas = sorted({b["class_name"] for b in boxes})
    kosong = [k for k in kelas if k not in by_class]
    perlu = [{"pertanyaan": f"Knowledge base kelas '{k}' belum diisi. Mohon lengkapi "
                            f"data/knowledge/{k}.md (penyebab, parameter, tindakan).",
              "alasan": "Belum ada sumber untuk kelas ini di knowledge base."}
             for k in kosong]
    # Konteks yang terambil belum tentu memuat semua bullet seksi. Untuk laporan
    # lengkap, tambahkan semua bullet terisi dari kelas terdeteksi, bukan karang.
    for cls in kelas:
        for h in get_searcher().chunks:
            if h.class_name != cls or h.meta.get("sumber_belum_lengkap"):
                continue
            key = {"Penyebab": "penyebab", "Parameter Proses": "parameter_proses",
                   "Tindakan Korektif": "tindakan_korektif",
                   "Tindakan Preventif": "tindakan_preventif"}.get(h.section)
            if key and h.text not in by_class[cls][key]:
                by_class[cls][key].append(h.text)
    return {
        "ringkasan": (f"{len(boxes)} cacat terdeteksi pada {len(kelas)} kelas. "
                      f"Verdict {verdict.get('verdict')} ({verdict.get('detail')}), "
                      f"skor {verdict.get('score')}/100, coverage {verdict.get('coverage_pct')}%. "
                      f"Laporan disusun dari hasil retrieval tanpa LLM."),
        "cacat": list(by_class.values()),
        "catatan_operator": "Laporan retrieval-only: jalankan Ollama untuk narasi lengkap.",
        "perlu_konfirmasi": perlu,
        "sumber_belum_lengkap": bool(kosong),
        "llm_status": "unavailable",
        "llm_error": reason,
    }


def build_inspection_report(boxes: List[Dict], verdict: Dict,
                            top_k: int = 8) -> Dict:
    """Entry point Tahap 3. boxes: [{class_name, confidence, area_pct, severity?}]"""
    searcher = get_searcher()
    query = _build_query(boxes)
    hits = searcher.search(query, top_k=top_k)

    for cls in {b["class_name"] for b in boxes}:
        class_hits = searcher.search(f"{cls} penyebab tindakan parameter proses",
                                     top_k=3, class_filter=cls)
        present_sections = {h["section"] for h in hits if h["class_name"] == cls}
        # Laporan butuh ragam seksi, bukan hanya beberapa bullet dari seksi populer.
        for section in ("Penyebab", "Parameter Proses", "Tindakan Korektif",
                        "Tindakan Preventif", "Keputusan", "Referensi"):
            if section not in present_sections:
                same = [h for h in searcher.chunks
                        if h.class_name == cls and h.section == section]
                filled = [h for h in same if not h.meta.get("sumber_belum_lengkap")]
                for h in (filled or same):
                    hits.append({"class_name": h.class_name, "section": h.section,
                                 "text": h.text, "meta": h.meta, "score": 0.0})
                if same:
                    present_sections.add(section)
        if cls not in {h["class_name"] for h in hits}:
            hits.extend(class_hits)
    # Keep all detected-class sections; cap only unrelated context from global retrieval.
    detected_classes = {b["class_name"] for b in boxes}
    relevant = [h for h in hits if h["class_name"] in detected_classes]
    other = [h for h in hits if h["class_name"] not in detected_classes]
    hits = relevant + other[:top_k]

    sitasi = [{"class_name": h["class_name"], "section": h["section"],
               "text": h["text"], "score": h["score"]} for h in hits]
    kb_kosong = all(h.get("meta", {}).get("sumber_belum_lengkap") for h in hits) if hits else True

    status = ollama_status()
    if not status["available"]:
        report = _fallback_report(boxes, hits, verdict, status.get("error", "ollama tidak jalan"))
    else:
        try:
            report = _call_ollama(boxes, hits, verdict)
            report["llm_status"] = "ok"
        except Exception as e:
            report = _fallback_report(boxes, hits, verdict, f"{type(e).__name__}: {e}")

    report.setdefault("perlu_konfirmasi", [])
    report.setdefault("cacat", [])
    report.setdefault("sumber_belum_lengkap", False)
    report["sumber_belum_lengkap"] = bool(report["sumber_belum_lengkap"] or kb_kosong)
    report["verdict"] = verdict
    report["sitasi"] = sitasi
    report["search"] = {"mode": searcher.mode, "query": query, "jumlah_konteks": len(hits)}
    report["llm"] = {"model": status["model"], "status": report["llm_status"],
                     "url": status["url"]}
    return report


_SEARCHER: Optional[HybridSearcher] = None


def get_searcher() -> HybridSearcher:
    global _SEARCHER
    if _SEARCHER is None:
        use_dense = os.environ.get("RAG_DENSE", "1") != "0"
        _SEARCHER = HybridSearcher(use_dense=use_dense)
    return _SEARCHER


if __name__ == "__main__":
    from shared.constants import decide  # type: ignore
    demo = [{"class_name": "short_shot", "confidence": 0.82, "area_pct": 1.4},
            {"class_name": "flash", "confidence": 0.61, "area_pct": 0.3}]
    print(json.dumps(build_inspection_report(demo, decide(demo)), ensure_ascii=False, indent=2)[:2000])