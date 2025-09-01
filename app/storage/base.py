from typing import Protocol, Tuple

class Storage(Protocol):
    def save_png(self, png_bytes: bytes) -> Tuple[str, int, int, int]:
        ...

    def save_audio(self, wav_bytes: bytes, ext: str = "wav") -> str:
        """Save audio bytes and return a public URL."""
        ...
