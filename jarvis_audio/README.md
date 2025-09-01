# JarvisX

Enterprise-grade local-first voice assistant. Press **Enter** to exit (if `keyboard` installed) or use **Ctrl+C**.

## Commands
- `python -m jarvisx converse` – live conversation (ASR → LLM → TTS)
- `python -m jarvisx transcribe <wavfile>` – transcribe file
- `python -m jarvisx say "text" --lang en` – speak text

## Troubleshooting
- **No keyboard exit?** Install `keyboard` as admin or use Ctrl+C.
- **No Piper voice?** Run `python scripts/install_piper_models.py`.
- **ASR too slow?** Set `ASR_BEAM=1`, disable `asr.vad_filter`, and ensure CPU AVX2.


