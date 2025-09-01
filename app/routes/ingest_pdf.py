# app/routes/ingest_pdf.py
from fastapi import APIRouter, UploadFile, File
from app.utils.parser import parse_pdf
from app.core.vectorstore import upsert, hash_text
from app.core.logger import get_logger
import datetime

router = APIRouter(prefix="/pdf")
logger = get_logger(__name__)

@router.post("/")
async def ingest_pdf(file: UploadFile = File(...)):
    raw_bytes = await file.read()

    # 1️⃣  Split PDF ➜ text chunks
    text_chunks = [t.strip() for t in parse_pdf(raw_bytes) if t.strip()]
    if not text_chunks:
        raise ValueError("PDF contained no extractable text.")

    # 2️⃣  Build metadata (add **doc_name**)
    ts = datetime.datetime.utcnow().isoformat()
    meta = [
        {
            "source":  "PDF",
            "filename": file.filename,
            "doc_name": file.filename,         # ⭐ NEW
            "timestamp": ts,
            "hash": hash_text(chunk),
            "text": chunk,
        }
        for chunk in text_chunks
    ]

    # 3️⃣  Upsert
    upsert("merchdoc", text_chunks, meta)
    logger.info(f"📄  Ingested {len(text_chunks)} chunks from {file.filename}")
    return {"status": "success", "chunks_ingested": len(text_chunks)}
