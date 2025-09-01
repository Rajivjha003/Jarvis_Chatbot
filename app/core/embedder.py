"""
app/core/embedder.py
--------------------

Hybrid embedding helpers:

* Dense encoder  -> Vertex AI **text-embedding-005** (via custom wrapper)
* Sparse encoder -> SPLADE (naver/splade-cocondenser-ensembledistil)
* Reranker       -> BGE Cross-Encoder (BAAI/bge-reranker-large)

The dense encoder off-loads heavy computation to Vertex AI, so no local
GPU/CPU load is required.

Environment variables
---------------------
VERTEX_SA_KEY_PATH : absolute/relative path to service-account JSON
VERTEX_LOCATION    : (optional) Vertex region, default **us-central1**
"""

from __future__ import annotations

import os
from functools import lru_cache
from typing import List

from sentence_transformers import CrossEncoder, SparseEncoder

from app.core.vertex_embeddings import VertexEmbeddings

# ─────────────────────────────── configuration ──────────────────────────────
_VERTEX_KEY = os.getenv("VERTEX_SA_KEY_PATH", "service-account-key.json")
_VERTEX_LOC = os.getenv("VERTEX_LOCATION", "us-central1")

_SPARSE_MODEL = "naver/splade-cocondenser-ensembledistil"
_RERANK_MODEL = "BAAI/bge-reranker-large"  # cross-encoder reranker
# ────────────────────────────────────────────────────────────────────────────


# ----------------------------- encoders (cached) ----------------------------
@lru_cache
def dense_encoder() -> VertexEmbeddings:
    """Singleton Vertex AI embedding client (token auto-refreshes)."""
    return VertexEmbeddings(key_path=_VERTEX_KEY, location=_VERTEX_LOC)


@lru_cache
def sparse_encoder() -> SparseEncoder:
    return SparseEncoder(_SPARSE_MODEL)


@lru_cache
def reranker() -> CrossEncoder:
    return CrossEncoder(_RERANK_MODEL)


# --------------------------- public helper APIs -----------------------------
def embed_dense(texts: List[str]) -> List[List[float]]:
    """
    Dense embeddings via Vertex AI.

    Parameters
    ----------
    texts : List[str]
        Raw text chunks or queries.

    Returns
    -------
    List[List[float]]
        768-dimensional floating-point vectors.
    """
    return dense_encoder().embed_documents(texts)


def embed_sparse(texts: List[str]):
    """
    Sparse SPLADE embeddings (COO indices + values) ready for Pinecone hybrid
    upsert / query.
    """
    embeddings = sparse_encoder().encode(texts)
    return [
        {
            "indices": embedding.coalesce().indices()[0].tolist(),
            "values": embedding.coalesce().values().tolist(),
        }
        for embedding in embeddings
    ]


def rerank_pairs(query: str, docs: List[str]) -> List[float]:
    """
    Cross-encoder reranking scores; higher is better.
    """
    pairs = [[query, d] for d in docs]
    return reranker().predict(pairs).tolist()
