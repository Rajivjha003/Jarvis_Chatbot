from fastapi import APIRouter
from pydantic import BaseModel
from app.utils.parser import parse_sql_table
from app.core.vectorstore import upsert, hash_text
import datetime
from app.core.logger import get_logger

logger = get_logger(__name__)

# ⚠️  prefix changed from "/ingest/sql"  →  "/sql"
router = APIRouter(prefix="/sql")

class SQLIngestRequest(BaseModel):
    table_name: str

@router.post("/")
async def ingest_sql(request: SQLIngestRequest):
    chunks = parse_sql_table(request.table_name)
    metadata = [
        {
            "source": "Postgres",
            "table": request.table_name,
            "timestamp": str(datetime.datetime.utcnow()),
            "hash": hash_text(chunk),
            "text": chunk,
        }
        for chunk in chunks
    ]
    upsert("merchdata", chunks, metadata)
    logger.info(f"📊 Ingested SQL table: {request.table_name}")
    return {"status": "success", "rows_ingested": len(chunks)}
