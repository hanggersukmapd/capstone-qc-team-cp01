"""Hybrid search: BM25 (lexical) + dense embedding (semantic) → Reciprocal Rank Fusion.

Dense bersifat opsional: jika sentence-transformers/torch tidak terpasang,
modul tetap jalan dengan BM25 saja (mode `lexical_only`).
"""

from __future__ import annotations
import re
from typing import List, Dict, Optional
from pathlib import Path

from .kb import KBChunk, load_all_knowledge

# --- Tokenizer sederhana -------------------------------------------------
_WORD = re.compile(r"[a-z0-9_]+")


def tokenize(text: str) -> List[str]:
    return _WORD.findall(text.lower())


# --- BM25 -----------------------------------------------------------------
class BM25Index:
    def __init__(self, chunks: List[KBChunk]):
        from rank_bm25 import BM25Okapi
        self.chunks = chunks
        corpus = [tokenize(c.text + " " + c.section + " " + c.class_name.replace("_", " "))
                  for c in chunks]
        self.bm25 = BM25Okapi(corpus)

    def search(self, query: str, top_k: int = 10) -> List[tuple[int, float]]:
        scores = self.bm25.get_scores(tokenize(query))
        ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)
        return [(i, float(s)) for i, s in ranked[:top_k] if s > 0]


# --- Dense ---------------------------------------------------------------
class DenseIndex:
    MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

    def __init__(self, chunks: List[KBChunk]):
        from sentence_transformers import SentenceTransformer
        import numpy as np
        self._np = np
        self.chunks = chunks
        self.model = SentenceTransformer(self.MODEL_NAME)
        texts = [f"{c.class_name} {c.section}: {c.text}" for c in chunks]
        self.emb = self.model.encode(texts, normalize_embeddings=True,
                                     convert_to_numpy=True, show_progress_bar=False)

    def search(self, query: str, top_k: int = 10) -> List[tuple[int, float]]:
        q = self.model.encode([query], normalize_embeddings=True,
                              convert_to_numpy=True, show_progress_bar=False)[0]
        sims = self.emb @ q
        ranked = sorted(enumerate(sims), key=lambda x: x[1], reverse=True)
        return [(i, float(s)) for i, s in ranked[:top_k]]


# --- Fusion ---------------------------------------------------------------
def rrf(rankings: List[List[tuple[int, float]]], k: int = 60) -> List[tuple[int, float]]:
    """Reciprocal Rank Fusion. rankings = list of [(doc_idx, score)]."""
    acc: Dict[int, float] = {}
    for ranking in rankings:
        for rank, (idx, _score) in enumerate(ranking, start=1):
            acc[idx] = acc.get(idx, 0.0) + 1.0 / (k + rank)
    return sorted(acc.items(), key=lambda x: x[1], reverse=True)


# --- Public API -----------------------------------------------------------
class HybridSearcher:
    def __init__(self, use_dense: bool = True, chunks: Optional[List[KBChunk]] = None):
        self.chunks = chunks if chunks is not None else load_all_knowledge()
        self.lexical = BM25Index(self.chunks) if self.chunks else None
        self.dense: Optional[DenseIndex] = None
        self.mode = "lexical_only"
        if use_dense and self.chunks:
            try:
                self.dense = DenseIndex(self.chunks)
                self.mode = "hybrid"
            except Exception as e:  # torch/sentence-transformers tidak ada
                self.dense_error = f"{type(e).__name__}: {e}"

    def search(self, query: str, top_k: int = 6,
               class_filter: Optional[str] = None) -> List[Dict]:
        """Kembalikan list hasil terurut, masing-masing berisi chunk + skor."""
        if not self.chunks:
            return []
        rankings = []
        if self.lexical:
            rankings.append(self.lexical.search(query, top_k=max(top_k * 3, 20)))
        if self.dense:
            rankings.append(self.dense.search(query, top_k=max(top_k * 3, 20)))

        fused = rrf(rankings)
        out: List[Dict] = []
        degraded: List[Dict] = []
        for idx, score in fused:
            c = self.chunks[idx]
            if class_filter and c.class_name != class_filter:
                continue
            item = {
                "class_name": c.class_name,
                "section": c.section,
                "text": c.text,
                "meta": c.meta,
                "score": round(score, 6),
            }
            # Placeholder (<!-- TODO -->) hanya dipakai bila tidak ada isi nyata,
            # supaya halaman yang belum diisi tidak menggeser hasil yang sudah diisi.
            if c.meta.get("sumber_belum_lengkap"):
                degraded.append(item)
                continue
            out.append(item)
            if len(out) >= top_k:
                return out
        return (out + degraded)[:top_k]


if __name__ == "__main__":
    hs = HybridSearcher(use_dense=False)
    print("mode:", hs.mode, "chunks:", len(hs.chunks))
    for r in hs.search("short shot penyebab tekanan injeksi kurang", top_k=5):
        print(r["score"], r["class_name"], r["section"], "|", r["text"][:70])