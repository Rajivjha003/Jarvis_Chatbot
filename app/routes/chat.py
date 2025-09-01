from fastapi import APIRouter
from pydantic import BaseModel
from typing import Any, Dict, List, Optional
from app.core.llm import smart_chat_response
from app.storage.factory import get_storage
import logging, base64

router = APIRouter()
log = logging.getLogger("uvicorn.error")
storage = get_storage()


class ChatRequest(BaseModel):
    query: str
    variables: Optional[Dict[str, Any]] = None


@router.post("/")
async def chat_endpoint(request: ChatRequest):
    out: Dict[str, Any] = smart_chat_response(request.query)

    text: str = out.get("response") or ""
    sources: List[str] = out.get("sources") or []

    # Image may come as base64 (common) or direct URL (future/hosted)
    img_url: Optional[str] = out.get("image_url")
    img_b64: Optional[str] = out.get("image")

    attachments: List[Dict[str, Any]] = []

    if img_url and isinstance(img_url, str):
        attachments.append({
            "type": "image",
            "mime": "image/png",
            "url": img_url,
            "width": out.get("width"),
            "height": out.get("height"),
            "size_bytes": out.get("size_bytes"),
            "alt": "Generated image",
        })
        log.info("→ /chat image url=%s", img_url)

    elif img_b64:
        try:
            # Support "data:image/png;base64,..." or raw base64
            b64_payload = img_b64.split(",", 1)[1] if img_b64.startswith("data:") else img_b64
            png_bytes = base64.b64decode(b64_payload)
            url, w, h, size = storage.save_png(png_bytes)
            attachments.append({
                "type": "image",
                "mime": "image/png",
                "url": url,
                "width": w,
                "height": h,
                "size_bytes": size,
                "alt": "Generated image",
            })
            log.info("→ /chat image url=%s size=%s w=%s h=%s", url, size, w, h)
        except Exception as e:
            log.exception("Failed to persist image: %s", e)

    # Canonical shape (attachments-first). Keep legacy fields temporarily.
    message: Dict[str, Any] = {
        "role": "assistant",
        "content": text or ("Here’s your image." if attachments else ""),
        "attachments": attachments,
    }

    resp: Dict[str, Any] = {
        "message": message,
        "sources": sources,
        # legacy (for older UI paths)
        "response": text,
        "image": img_b64 if (img_b64 and not attachments) else None,  # prefer URL via attachments
    }
    return resp
