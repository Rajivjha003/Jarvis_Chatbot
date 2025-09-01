from pathlib import Path
import os

# Public origin for URLs in responses (dev default)
BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000")

# Local media directory
MEDIA_DIR = Path(os.getenv("MEDIA_DIR", "media")).resolve()
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

# Storage backend selector: "local" now, "gcs" later
STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", "local")

# (Future) GCS config
GCS_BUCKET = os.getenv("GCS_BUCKET", "")
GCS_PREFIX = os.getenv("GCS_PREFIX", "media/")
GCS_PUBLIC_BASE = os.getenv("GCS_PUBLIC_BASE", "")
