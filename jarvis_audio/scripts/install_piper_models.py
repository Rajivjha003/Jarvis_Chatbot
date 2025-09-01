from __future__ import annotations
import argparse
from huggingface_hub import hf_hub_download
import os

# Examples:
#   python scripts/install_piper_models.py --en ryan/high --hi hi/hi_IN/priyamvada/medium

parser = argparse.ArgumentParser()
parser.add_argument("--dir", default="jarvisx/resources/voices")
parser.add_argument("--en", default="ryan/high", help="Format: <name>/<quality>")
parser.add_argument("--hi", default="hi/hi_IN/priyamvada/medium", help="Lang path for Hindi voice")
args = parser.parse_args()

os.makedirs(args.dir, exist_ok=True)

def dl(lang_path: str, basename: str | None = None):
    if "/" in lang_path and basename is None:
        # assume final segment naming: en/en_US/ryan/high -> en_US-ryan-high
        parts = lang_path.split("/")
        if len(parts) >= 4:
            basename = f"{parts[1]}-{parts[2]}-{parts[3]}"  # en_US-ryan-high
    assert basename, "Provide basename or valid lang_path"
    onnx = hf_hub_download("rhasspy/piper-voices", f"{lang_path}/{basename}.onnx", local_dir=args.dir, local_dir_use_symlinks=False)
    jsn = hf_hub_download("rhasspy/piper-voices", f"{lang_path}/{basename}.onnx.json", local_dir=args.dir, local_dir_use_symlinks=False)
    print("Downloaded:", onnx, jsn)

# EN
name, quality = args.en.split("/")
dl(f"en/en_US/{name}/{quality}")
# HI
if args.hi:
    parts = args.hi.split("/")
    bn = parts[-1]
    dl(args.hi, bn if bn.endswith(("medium", "low", "high")) else None)