# app/routes/ingest_api.py
from fastapi import APIRouter

router = APIRouter(prefix="/ingest/api")

@router.get("/")
def dummy_api_ingest():
    return {"message": "API ingest route is ready (but not yet implemented)"}
