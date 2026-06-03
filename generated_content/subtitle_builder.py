"""Build subtitles from narration segments and audio timing."""

from pathlib import Path
from typing import Any, Dict, List


class SubtitleBuilder:
    @staticmethod
    def _format_timestamp(seconds: float) -> str:
        total_ms = int(round(seconds * 1000))
        hours = total_ms // 3_600_000
        total_ms %= 3_600_000
        minutes = total_ms // 60_000
        total_ms %= 60_000
        secs = total_ms // 1000
        ms = total_ms % 1000
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"

    @staticmethod
    def build_srt(segments_with_audio: List[Dict[str, Any]]) -> str:
        lines = []
        current_time = 0.0

        for idx, seg in enumerate(segments_with_audio, start=1):
            start = current_time
            end = current_time + float(seg["duration_sec"])
            current_time = end

            lines.append(str(idx))
            lines.append(
                f"{SubtitleBuilder._format_timestamp(start)} --> "
                f"{SubtitleBuilder._format_timestamp(end)}"
            )
            lines.append(seg["text"].strip())
            lines.append("")

        return "\n".join(lines)

    @staticmethod
    def save_srt(srt_text: str, path: str) -> None:
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(srt_text, encoding="utf-8")

