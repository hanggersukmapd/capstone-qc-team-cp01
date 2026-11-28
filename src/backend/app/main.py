"""FastAPI — Tahap 3 (Inspeksi Cacat Produk, RAG).

Tahap 1 (ada/tidak cacat) dan 2 (lokasi & luas) sengaja 501: model YOLO milik
Rifan belum ada. Set DEMO_MODE=1 untuk mengaktifkan /detect palsu yang JELAS
ditandai `mock: true` supaya UI bisa didemokan tanpa mengarang hasil model.
"""

from __future__ import annotations
import os
import sys
import time
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "src"
FRONTEND = ROOT / "src" / "frontend" / "out"
sys.path.insert(0, str(SRC))

from shared.constants import CLASS_NAMES, CLASS_INFO, decide  # noqa: E402
from rag.rag import build_inspection_report, ollama_status, get_searcher  # noqa: E402
from rag.kb import CLASS_META, load_all_knowledge  # noqa: E402

DEMO_MODE = os.environ.get("DEMO_MODE", "0") == "1"
START = time.time()

app = FastAPI(title="QC Inspeksi Cacat — Tahap 3", version="0.1.0")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)


class Box(BaseModel):
    class_name: str = Field(..., description="salah satu dari 12 kelas cacat")
    confidence: float = Field(..., ge=0.0, le=1.0)
    area_pct: float = Field(..., ge=0.0, description="luas cacat dalam % area gambar")
    bbox: Optional[List[float]] = None


class InspectionRequest(BaseModel):
    boxes: List[Box] = []
    top_k: int = 8


@app.get("/api/health")
def health():
    kb = load_all_knowledge()
    return {"status": "ok", "uptime_s": round(time.time() - START, 1),
            "tahap_aktif": 3, "demo_mode": DEMO_MODE,
            "kb_chunks": len(kb),
            "search_mode": get_searcher().mode}


@app.get("/api/taxonomy")
def taxonomy():
    return [{"class_name": n, **CLASS_INFO[n]} for n in CLASS_NAMES]


@app.get("/api/kb/status")
def kb_status():
    chunks = load_all_knowledge()
    per_class = {}
    for c in chunks:
        d = per_class.setdefault(c.class_name, {"chunks": 0, "terisi": 0, "sections": set()})
        d["chunks"] += 1
        if not c.meta.get("sumber_belum_lengkap"):
            d["terisi"] += 1
        d["sections"].add(c.section)
    return {"total_chunks": len(chunks),
            "llm": ollama_status(),
            "search_mode": get_searcher().mode,
            "per_kelas": [{"class_name": k, "chunks": v["chunks"],
                           "terisi": v["terisi"], "sections": sorted(v["sections"]),
                           "kode": CLASS_META[k]["kode"], "severity": CLASS_META[k]["severity"]}
                          for k, v in per_class.items()]}


@app.post("/api/rag/search")
def rag_search(q: str, top_k: int = 6, class_name: Optional[str] = None):
    return {"mode": get_searcher().mode,
            "results": get_searcher().search(q, top_k=top_k, class_filter=class_name)}


@app.post("/api/inspection/report")
def inspection_report(req: InspectionRequest):
    boxes = [b.model_dump(exclude_none=True) for b in req.boxes]
    verdict = decide(boxes)
    return build_inspection_report(boxes, verdict, top_k=req.top_k)


@app.post("/api/detect")
async def detect(file: UploadFile = File(...)):
    """Tahap 1–2 (YOLO) belum ada. Tanpa DEMO_MODE → 501 jujur."""
    if not DEMO_MODE:
        raise HTTPException(501, detail={
            "pesan": "Tahap 1–2 (deteksi cacat & luas) belum aktif: model YOLO belum tersedia.",
            "tahap": [1, 2], "aktif": 3,
        })
    await file.read()
    demo_boxes = [
        {"class_name": "short_shot", "confidence": 0.82, "area_pct": 1.4},
        {"class_name": "flash", "confidence": 0.61, "area_pct": 0.3},
    ]
    return {"mock": True,
            "catatan": "DEMO_MODE=1 — kotak ini BUKAN keluaran model, hanya untuk demo alur.",
            "boxes": demo_boxes, "stats": {"total": len(demo_boxes),
                                           "coverage_pct": sum(b["area_pct"] for b in demo_boxes)},
            "verdict": decide(demo_boxes)}


if FRONTEND.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND), html=True), name="ui")


@app.get("/")
def root():
    if FRONTEND.exists():
        return FileResponse(str(FRONTEND / "index.html"))
    return {"pesan": "UI belum dibangun. Jalankan: cd src/frontend && npm run build",
            "api_docs": "/docs"}