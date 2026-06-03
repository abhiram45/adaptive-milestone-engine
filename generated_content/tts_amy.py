"""Synthesize narration audio with en_US-amy-medium.onnx."""

from pathlib import Path
from typing import Any, Dict, List, Optional
import wave


class AmyTTS:
    def __init__(self, model_path: str, config_path: Optional[str] = None) -> None:
        self.model_path = model_path
        self.config_path = config_path
        self._voice = None
        self._load_backend()

    def _load_backend(self) -> None:
        try:
            from piper.voice import PiperVoice
        except Exception as e:
            raise RuntimeError(
                "Failed to import PiperVoice. Install the Piper runtime in this environment."
            ) from e

        if not Path(self.model_path).exists():
            raise FileNotFoundError(f"Amy model not found: {self.model_path}")

        try:
            self._voice = PiperVoice.load(self.model_path)
        except Exception as e:
            raise RuntimeError(
                f"Failed to load Piper Amy voice from model={self.model_path}"
            ) from e

    @staticmethod
    def estimate_duration(text: str, words_per_minute: int = 140) -> float:
        words = len((text or "").split())
        if words == 0:
            return 1.0
        minutes = words / words_per_minute
        return max(1.0, minutes * 60.0)

    def synthesize_text(self, text: str, output_wav_path: str) -> Dict[str, Any]:
        out = Path(output_wav_path)
        out.parent.mkdir(parents=True, exist_ok=True)

        if self._voice is None:
            raise RuntimeError("Piper Amy voice is not loaded.")

        try:
            with wave.open(str(out), "wb") as wav_file:
                # Preferred Piper API for writing directly to WAV
                self._voice.synthesize_wav(text, wav_file=wav_file)
        except AttributeError:
            # Fallback for older/alternate Piper APIs
            try:
                with wave.open(str(out), "wb") as wav_file:
                    self._voice.synthesize(text, wav_file)
            except Exception as e:
                raise RuntimeError(
                    f"Failed to synthesize audio for output path: {output_wav_path}"
                ) from e
        except Exception as e:
            raise RuntimeError(
                f"Failed to synthesize audio for output path: {output_wav_path}"
            ) from e

        return {
            "backend": "piper",
            "output_wav": str(out),
            "estimated_duration_sec": self.estimate_duration(text),
        }

    def synthesize_segments(
        self,
        node_id: str,
        segments: List[Dict[str, Any]],
        output_dir: str,
    ) -> List[Dict[str, Any]]:
        outputs = []
        for seg in segments:
            seg_id = seg["segment_id"]
            text = seg["text"]
            slide_id = seg["slide_id"]
            wav_path = f"{output_dir}/{node_id}_{seg_id}.wav"

            result = self.synthesize_text(text, wav_path)
            outputs.append(
                {
                    "segment_id": seg_id,
                    "slide_id": slide_id,
                    "text": text,
                    "audio_path": result["output_wav"],
                    "duration_sec": result["estimated_duration_sec"],
                    "backend": result["backend"],
                }
            )
        return outputs