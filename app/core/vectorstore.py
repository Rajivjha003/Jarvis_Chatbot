# app/core/vectorstore.py

import os, hashlib
from typing import List
from dotenv import load_dotenv
from langchain.schema import Document
from app.core.embedder import embed_dense, embed_sparse, rerank_pairs
from pinecone import Pinecone, ServerlessSpec
from app.core.logger import get_logger
logger = get_logger(__name__)



load_dotenv()

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

HYBRID_INDEXES = {
    "merchdoc": {"dimension": 768, "metric": "dotproduct", "cloud": "aws", "region": "us-east-1"},
    "merchdata": {"dimension": 768, "metric": "dotproduct", "cloud": "aws", "region": "us-east-1"},
}

def hybrid_query(q: str, primary: str, secondary: str):
    docs = query(primary, q)
    if not docs:
        docs = query(secondary, q)
    return docs


def ensure_indexes():
    existing = [idx["name"] for idx in pc.list_indexes()]
    for name, spec in HYBRID_INDEXES.items():
        if name not in existing:
            print(f"[⚙️] Creating Pinecone index: {name}")
            pc.create_index(
                name=name,
                dimension=spec["dimension"],
                metric=spec["metric"],
                spec=ServerlessSpec(cloud=spec["cloud"], region=spec["region"])
            )
        else:
            print(f"[ℹ️] Index '{name}' already exists.")

ensure_indexes()

index = {name: pc.Index(name=name) for name in HYBRID_INDEXES}

def hash_text(s: str) -> str:
    return hashlib.md5(s.encode()).hexdigest()[:12]

def upsert(index_name: str, chunks: list[str], metas: list[dict]) -> None:
    dense = embed_dense(chunks)
    sparse = embed_sparse(chunks)
    payload = [
        {
            "id": hash_text(m["text"]),
            "values": d,
            "sparse_values": s,
            "metadata": m | {"hash": hash_text(m["text"])}
        }
        for d, s, m in zip(dense, sparse, metas)
    ]
    
    index[index_name].upsert(vectors=payload)
    logger.info(f"🔼 Upserting {len(payload)} vectors to {index_name}")
    print(f"[✅] Upserted {len(payload)} vectors → {index_name}")

def query(index_name: str, q: str, k: int = 10) -> List[Document]:
    dq = embed_dense([q])[0]
    sq = embed_sparse([q])[0]
    res = index[index_name].query(
        vector=dq,
        sparse_vector=sq,
        top_k=k,
        include_metadata=True
    )
    matches = res.get("matches") or []
    for match in res["matches"]:
        print("SCORE:", match["score"])
        print("TEXT:", match["metadata"]["text"][:300])
        
    texts = [m["metadata"]["text"] for m in matches]
    scores = rerank_pairs(q, texts)
    top = sorted(zip(matches, scores), key=lambda x: x[1], reverse=True)[:5]
    logger.info(f"🔍 Querying index={index_name} for: {q[:50]}...")
    return [
        Document(page_content=m["metadata"]["text"], metadata=m["metadata"])
        for m, _ in top
    ]
