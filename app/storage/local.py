from pathlib import Path
from typing import Tuple
from datetime import datetime
import uuid, io, os
from app.config import MEDIA_DIR, BASE_URL

try:
    from PIL import Image
except Exception:
    Image = None  # type: ignore

def _atomic_write(path: Path, data: bytes):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_bytes(data)
    os.replace(tmp, path)

class LocalStorage:
    def save_png(self, png_bytes: bytes) -> Tuple[str, int, int, int]:
        dt = datetime.utcnow()
        rel = Path(f"{dt:%Y/%m/%d}") / f"{uuid.uuid4().hex}.png"
        out = MEDIA_DIR / rel
        _atomic_write(out, png_bytes)

        w = h = 0
        if Image:
            with Image.open(io.BytesIO(png_bytes)) as im:
                w, h = im.size

        url = f"{BASE_URL}/media/{rel.as_posix()}"
        return url, w, h, len(png_bytes)
    
    def save_audio(self, wav_bytes: bytes, ext: str = "wav") -> str:
        dt = datetime.utcnow()
        rel = Path(f"{dt:%Y/%m/%d}") / f"{uuid.uuid4().hex}.{ext}"
        out = MEDIA_DIR / rel
        _atomic_write(out, wav_bytes)
        return f"{BASE_URL}/media/{rel.as_posix()}"