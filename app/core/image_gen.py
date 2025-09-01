"""
Offline-first Kandinsky 2.1 image generator.
Returns a base-64 PNG string ready to persist or serve.
"""

from __future__ import annotations
import os, torch, base64, logging
from pathlib import Path
from functools import lru_cache
from io import BytesIO
from diffusers import KandinskyPriorPipeline, KandinskyPipeline

# --- quiet noisy bars/logs ---
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("DISABLE_TQDM", "1")

log = logging.getLogger("app.core.image_gen")

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
DTYPE  = torch.float16 if DEVICE == "cuda" else torch.float32

ROOT        = Path(__file__).resolve().parents[2]
HF_ROOT     = ROOT / "hf_model"

_MAIN_CANDIDATES  = [
    os.getenv("KANDINSKY_MODEL_PATH"),
    HF_ROOT / "~" / "hf_models" / "kandinsky-2-1",
    HF_ROOT / "kandinsky-2-1",
]
_PRIOR_CANDIDATES = [
    os.getenv("KANDINSKY_PRIOR_PATH"),
    HF_ROOT / "kandinsky-2-1-prior",
]

def _first_existing(paths) -> str | None:
    for p in paths:
        if p and Path(p).is_dir():
            return str(p)
    return None

MAIN_MODEL  = _first_existing(_MAIN_CANDIDATES)  or "kandinsky-community/kandinsky-2-1"
PRIOR_MODEL = _first_existing(_PRIOR_CANDIDATES) or "kandinsky-community/kandinsky-2-1-prior"

@lru_cache(maxsize=1)
def _load_pipelines():
    log.info(f"🎨 Loading Kandinsky main from:  {MAIN_MODEL}")
    log.info(f"🎨 Loading Kandinsky prior from: {PRIOR_MODEL}")
    prior = KandinskyPriorPipeline.from_pretrained(PRIOR_MODEL, torch_dtype=DTYPE).to(DEVICE)
    pipe  = KandinskyPipeline.from_pretrained(MAIN_MODEL,  torch_dtype=DTYPE).to(DEVICE)
    return prior, pipe

@torch.inference_mode()
def generate(prompt: str,
             negative_prompt: str = "blurry, distorted",
             height: int = 512,
             width: int = 512) -> str:
    """
    Returns a base-64 encoded PNG string.
    """
    prior, pipe = _load_pipelines()
    prior_out = prior(prompt=prompt,
                      negative_prompt=negative_prompt,
                      guidance_scale=4.0,
                      num_inference_steps=25,
                      return_dict=True)
    img = pipe(prompt=prompt,
               image_embeds=prior_out.image_embeds,
               negative_image_embeds=prior_out.negative_image_embeds,
               num_inference_steps=30,
               height=height,
               width=width,
               guidance_scale=7.0).images[0]
    buf = BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")
