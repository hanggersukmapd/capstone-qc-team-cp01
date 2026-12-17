"""Penyimpanan hasil deteksi (SQLite stdlib) + agregat untuk dashboard.

Tanpa dependensi baru. File DB: app/data/qc.db (override QC_DB_PATH).
Dua tabel:
  detections(id, ts, source, verdict, score, part, n_defects, infer_ms)
  defects(det_id, class_name, confidence, area_pct)
"""
from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Iterable, Optional

DB_PATH = Path(os.environ.get("QC_DB_PATH") or Path(__file__).resolve().parent / "data" / "qc.db")
PART_NAME = os.environ.get("PART_NAME", "PLASTIC GEAR A-12")

SCHEMA = """
CREATE TABLE IF NOT EXISTS detections (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    ts        TEXT NOT NULL,
    source    TEXT NOT NULL,
    verdict   TEXT NOT NULL,
    score     INTEGER,
    part      TEXT,
    n_defects INTEGER NOT NULL DEFAULT 0,
    infer_ms  REAL
);
CREATE TABLE IF NOT EXISTS defects (
    det_id     INTEGER NOT NULL REFERENCES detections(id) ON DELETE CASCADE,
    class_name TEXT NOT NULL,
    confidence REAL,
    area_pct   REAL
);
CREATE INDEX IF NOT EXISTS ix_det_ts ON detections(ts);
CREATE INDEX IF NOT EXISTS ix_def_det ON defects(det_id);
CREATE INDEX IF NOT EXISTS ix_def_cls ON defects(class_name);
"""

_ready = False


def conn() -> sqlite3.Connection:
    global _ready
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB_PATH, timeout=10)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA journal_mode=WAL")
    if not _ready:
        c.executescript(SCHEMA)
        _ready = True
    return c


def record(payload: dict, source: str, part: Optional[str] = None) -> int:
    """Simpan satu hasil deteksi. payload = keluaran Predictor.predict_*."""
    boxes: Iterable[dict] = payload.get("boxes") or []
    boxes = list(boxes)
    verdict = (payload.get("verdict") or {}).get("verdict", "ACCEPT")
    ts = datetime.now().isoformat(timespec="seconds")
    with conn() as c:
        cur = c.execute(
            "INSERT INTO detections(ts, source, verdict, score, part, n_defects, infer_ms)"
            " VALUES (?,?,?,?,?,?,?)",
            (ts, source, verdict, (payload.get("verdict") or {}).get("score"),
             part or PART_NAME, len(boxes), payload.get("infer_ms")),
        )
        det_id = int(cur.lastrowid or 0)
        if boxes:
            c.executemany(
                "INSERT INTO defects(det_id, class_name, confidence, area_pct) VALUES (?,?,?,?)",
                [(det_id, b.get("class_name"), b.get("confidence"), b.get("area_pct")) for b in boxes],
            )
    return det_id


def export_rows() -> list[dict[str, Any]]:
    """Semua baris inspeksi untuk ekspor CSV (urut terbaru dulu)."""
    with conn() as c:
        return [dict(r) for r in c.execute(
            "SELECT t.id, t.ts, t.source, t.verdict, t.score, t.part, t.n_defects,"
            " ROUND(t.infer_ms,0) infer_ms,"
            " (SELECT GROUP_CONCAT(class_name, '|') FROM defects WHERE det_id=t.id) classes"
            " FROM detections t ORDER BY t.id DESC")]


def summary(days: int = 7, source: Optional[str] = None) -> dict[str, Any]:
    """Agregat siap-render untuk dashboard.

    source=None -> semua data. source='model' -> hanya deteksi model asli
    (menyaring keluar baris gt_demo/mock/upload) supaya angka audit tidak
    tercampur data demo.
    """
    days = max(1, min(int(days), 90))
    since = (datetime.now() - timedelta(days=days - 1)).strftime("%Y-%m-%d")
    if source == "model":
        where, params = " WHERE source NOT IN ('gt_demo','mock','upload')", ()
    elif source:
        where, params = " WHERE source=?", (source,)
    else:
        where, params = "", ()
    with conn() as c:
        q = c.execute
        tot = q("SELECT COUNT(*) n FROM detections" + where, params).fetchone()["n"]
        byv = {r["verdict"]: r["n"] for r in
               q("SELECT verdict, COUNT(*) n FROM detections" + where + " GROUP BY verdict", params)}
        by_src = {r["source"]: r["n"] for r in
                  q("SELECT source, COUNT(*) n FROM detections GROUP BY source")}
        today = datetime.now().strftime("%Y-%m-%d")
        tot_today = q("SELECT COUNT(*) n FROM detections" + where +
                      (" AND " if where else " WHERE ") + "substr(ts,1,10)=?",
                      params + (today,)).fetchone()["n"]
        ng_today = q("SELECT COUNT(*) n FROM detections" + where +
                     (" AND " if where else " WHERE ") + "substr(ts,1,10)=? AND verdict<>'ACCEPT'",
                     params + (today,)).fetchone()["n"]
        classes = [dict(r) for r in q(
            "SELECT d.class_name, COUNT(*) n, ROUND(AVG(d.confidence)*100,1) conf,"
            " ROUND(SUM(d.area_pct),2) area"
            " FROM defects d JOIN detections t ON t.id=d.det_id"
            " WHERE substr(t.ts,1,10)>=?" + (" AND t.source NOT IN ('gt_demo','mock','upload')"
                                            if source == "model" else "") +
            " GROUP BY d.class_name ORDER BY n DESC", (since,))]
        by_day = [dict(r) for r in q(
            "SELECT substr(ts,1,10) day, COUNT(*) n,"
            " SUM(CASE WHEN verdict<>'ACCEPT' THEN 1 ELSE 0 END) ng"
            " FROM detections" + where + (" AND " if where else " WHERE ") + "substr(ts,1,10)>=?"
            " GROUP BY day ORDER BY day", params + (since,))]
        recent = [dict(r) for r in q(
            "SELECT t.id, t.ts, t.source, t.verdict, t.score, t.n_defects,"
            " ROUND(t.infer_ms,0) ms,"
            " (SELECT GROUP_CONCAT(class_name) FROM defects WHERE det_id=t.id) classes"
            " FROM detections t" + where + " ORDER BY t.id DESC LIMIT 20", params)]
        avg_ms = q("SELECT ROUND(AVG(infer_ms),0) ms, COUNT(*) n FROM detections"
                   + where + (" AND " if where else " WHERE ") + "infer_ms IS NOT NULL",
                   params).fetchone()
        last_ng = q("SELECT ts, verdict, (SELECT GROUP_CONCAT(class_name) FROM defects"
                    " WHERE det_id=detections.id) classes FROM detections" + where +
                    (" AND " if where else " WHERE ") + "verdict<>'ACCEPT'"
                    " ORDER BY id DESC LIMIT 1", params).fetchone()
        by_hour = [dict(r) for r in q(
            "SELECT substr(ts,12,2) h, COUNT(*) n,"
            " SUM(CASE WHEN verdict<>'ACCEPT' THEN 1 ELSE 0 END) ng"
            " FROM detections" + where + (" AND " if where else " WHERE ") + "substr(ts,1,10)=?"
            " GROUP BY h ORDER BY h", params + (today,))]

    ok = byv.get("ACCEPT", 0)
    ng = tot - ok
    return {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "part": PART_NAME,
        "window_days": days,
        "kpi": {
            "total": tot, "ok": ok, "ng": ng,
            "ng_rate": round(ng / tot * 100, 1) if tot else 0.0,
            "today_total": tot_today, "today_ng": ng_today,
            "today_ng_rate": round(ng_today / tot_today * 100, 1) if tot_today else 0.0,
            "avg_infer_ms": avg_ms["ms"] if avg_ms["n"] else None,
        },
        "verdicts": {"ACCEPT": byv.get("ACCEPT", 0), "REVIEW": byv.get("REVIEW", 0),
                     "REJECT": byv.get("REJECT", 0)},
        "classes": classes,
        "by_day": by_day,
        "by_hour": by_hour,
        "recent": recent,
        "by_source": by_src,
        "filter_source": source or "all",
        "last_ng": dict(last_ng) if last_ng else None,
    }
