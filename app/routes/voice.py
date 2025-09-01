from __future__ import annotations
import io
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.core.logger import get_logger
from app.storage.factory import get_storage

# Reuse the JarvisX components you already have
from jarvis_audio.jarvisx.config import Settings
from jarvis_audio.jarvisx.asr.whisper_faster import FasterWhisperASR
from jarvis_audio.jarvisx.tts.piper_tts import PiperTTS

log = get_logger(__name__)
router = APIRouter(prefix="/voice")

_cfg = Settings.load()

def _cuda() -> bool:
    try:
        import torch
        return torch.cuda.is_available()
    except Exception:
        return False

# Lazy singletons (keeps first-call overhead out of the hot path)
_ASR = FasterWhisperASR(
    model=_cfg.asr.model,
    device="cuda" if _cuda() else "cpu",
    compute_type=("float16" if _cuda() else "int8"),
    beam_size=_cfg.asr.beam_size,
    vad_filter=False,
    min_silence_ms=_cfg.asr.min_silence_ms,
    no_speech_threshold=_cfg.asr.no_speech_threshold,
    log_prob_threshold=_cfg.asr.log_prob_threshold,
)
v = _cfg.voices.piper
_TTS = PiperTTS(
    _cfg.voices.dir, v.en_voice, v.en_quality,
    v.hi_lang_path, v.hi_basename,
    v.length_scale, v.noise_scale, v.noise_w, v.sentence_silence,
    _cfg.audio.sample_rate, _cfg.audio.channels
)
_storage = get_storage()

@router.post("/turn")
async def voice_turn(audio: UploadFile = File(...)):
    """
    Accepts a single WAV (PCM16) utterance, returns:
      { text, reply, tts_url }
    """
    try:
        raw = await audio.read()
        if not raw:
            raise ValueError("no audio")
        # ASR (Faster-Whisper expects a wav-like file object)
        mem = io.BytesIO(raw); mem.seek(0)
        text, lang = _ASR.transcribe(mem, lang_hint=_cfg.asr.lang_hint)
        log.info("📝 ASR text=%r lang=%s", text, lang)
        if not text:
            return {"text": "", "reply": "", "tts_url": None}

        # LLM – reuse your existing smart router (keeps parity with chat)
        from app.core.llm import smart_chat_response
        out   = smart_chat_response(text)
        reply = out.get("response", "")

        # TTS – synthesize to WAV bytes (use Hindi voice if detected)
        if lang.startswith("hi") and _TTS.hi_tts is not None:
            wav = _TTS._synthesize(_TTS.hi_tts, reply, (_TTS.hi_onnx, _TTS.hi_json))
        else:
            wav = _TTS._synthesize(_TTS.en_tts, reply, (_TTS.en_onnx, _TTS.en_json))

        # Persist & return a URL (like images)
        url = _storage.save_audio(wav, ext="wav")
        log.info("🔊 TTS url=%s", url)
        return {"text": text, "reply": reply, "tts_url": url}
    except Exception as e:
        log.exception("voice_turn failed")
        raise HTTPException(status_code=400, detail=str(e))
