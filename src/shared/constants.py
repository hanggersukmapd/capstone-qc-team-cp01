"""Kontrak data bersama (satu sumber kebenaran untuk Wafiq, Rifan, Sukma).

Semua angka di sini HARUS identik dengan docs/defect_taxonomy.md.
Frontend (Sukma) menyalin nilai ini ke TypeScript; jangan hitung ulang di UI.
"""
from __future__ import annotations

# --- Kelas cacat (urutan = class id pada data.yaml) -----------------------
# Final 4 kelas (scope 17 Des 2026): dataset penelitian 1 part UPPR-CVR LWR-CVR.
# Total 920 img = 555 NG (4 kelas) + 365 OK.
# silver_streak dikeluarkan: hanya ada di GRILLE (di luar scope) dan folder
# NG - SILVER di UPPR-CVR kosong. Lihat docs/SESI_20261217_scope_1part.md.
CLASS_NAMES = [
    "short_shot", "flash", "filter_media_over", "minus_collar",
]

CLASS_INFO = {
    "short_shot":       {"kode": "D1", "kategori": "Dimensional", "severity": "kritis", "warna": "#da1e28"},
    "flash":            {"kode": "D2", "kategori": "Dimensional", "severity": "mayor",  "warna": "#f1c21b"},
    "filter_media_over":{"kode": "D3", "kategori": "Dimensional", "severity": "mayor",  "warna": "#f1c21b"},
    "minus_collar":     {"kode": "D4", "kategori": "Dimensional", "severity": "kritis", "warna": "#da1e28"},
}

SEVERITY_WEIGHT = {"kritis": 12.0, "mayor": 6.0, "minor": 2.0,
                   "none": 0.0, "unknown": 3.0}

COVERAGE_NG_PCT = 2.0
COVERAGE_PENALTY_FACTOR = 4.0
COVERAGE_PENALTY_CAP = 30.0
SCORE_CAP = {"kritis": 49, "luas": 69, "mayor": 69, "minor": 89, "ok": 100}

# brief dosen -> verdict internal
VERDICT_MAP = {"ACCEPT": "ok", "REVIEW": "minor", "REJECT": "kritis"}


def severity_of(class_name: str) -> str:
    return CLASS_INFO.get(class_name, {}).get("severity", "unknown")


def decide(boxes: list[dict]) -> dict:
    """boxes: [{class_name, confidence, area_pct}].

    Kembalikan skor 0-100, verdict, dan daftar rule yang terpicu
    (rules inilah yang ditampilkan ExplainPanel di dashboard Sukma).
    """
    if not boxes:
        return {"verdict": "ACCEPT", "detail": "OK - TIDAK ADA CACAT",
                "score": 100, "coverage_pct": 0.0, "rules": []}

    coverage = sum(float(b["area_pct"]) for b in boxes)
    unknown = SEVERITY_WEIGHT["unknown"]
    penalty = sum(SEVERITY_WEIGHT.get(severity_of(b["class_name"]), unknown)
                  * float(b["confidence"]) for b in boxes)
    cov_pen = min(coverage * COVERAGE_PENALTY_FACTOR, COVERAGE_PENALTY_CAP)
    score = int(max(0, min(100, round(100 - penalty - cov_pen))))

    sevs = {severity_of(b["class_name"]) for b in boxes}
    rules: list[str] = []

    if "kritis" in sevs:
        verdict, detail, kind = "REJECT", "NG - CACAT KRITIS", "kritis"
        rules.append("severity kritis terdeteksi -> REJECT")
    elif coverage >= COVERAGE_NG_PCT:
        verdict, detail, kind = "REJECT", "NG - CACAT LUAS", "luas"
        rules.append(f"coverage {coverage:.2f}% >= {COVERAGE_NG_PCT}% -> REJECT")
    elif "mayor" in sevs:
        verdict, detail, kind = "REVIEW", "REVIEW - CACAT MAYOR", "mayor"
        rules.append("severity mayor terdeteksi -> REVIEW")
    else:
        verdict, detail, kind = "ACCEPT", "OK - CACAT MINOR", "minor"
        rules.append("hanya cacat minor, coverage < ambang -> ACCEPT")

    rules.append(f"penalti severity {penalty:.2f} + coverage {cov_pen:.2f}")
    score = min(score, SCORE_CAP[kind])

    return {"verdict": verdict, "detail": detail, "score": score,
            "coverage_pct": round(coverage, 3), "rules": rules}


if __name__ == "__main__":
    assert len(CLASS_NAMES) == 4
    assert set(CLASS_NAMES) == set(CLASS_INFO)
    # tanpa box -> ACCEPT 100
    assert decide([])["score"] == 100
    # 1 kritis (minus_collar) -> REJECT, skor <= 49
    b = decide([{"class_name": "minus_collar", "confidence": 0.87, "area_pct": 1.0}])
    assert b["verdict"] == "REJECT" and b["score"] <= 49, b
    # mayor semua tapi coverage >= 2% -> REJECT luas, skor <= 69
    c = decide([{"class_name": "flash", "confidence": 0.9, "area_pct": 2.1}])
    assert c["verdict"] == "REJECT" and c["score"] <= 69, c
    # 1 mayor (flash) -> REVIEW
    d = decide([{"class_name": "flash", "confidence": 0.8, "area_pct": 0.5}])
    assert d["verdict"] == "REVIEW", d
    print("shared/constants.py: semua assert lulus")
