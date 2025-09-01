from pydantic import BaseModel
from typing import List, Optional, Literal

class ImageAttachment(BaseModel):
    type: Literal["image"] = "image"
    mime: str = "image/png"
    url: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None
    size_bytes: Optional[int] = None
    alt: Optional[str] = None

class Message(BaseModel):
    role: Literal["assistant","user"]
    content: str
    attachments: List[ImageAttachment] = []

class ChatRequest(BaseModel):
    query: str
    variables: dict | None = None

class ChatResponse(BaseModel):
    message: Message
    sources: List[str] = []
