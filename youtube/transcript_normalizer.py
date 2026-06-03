"""Normalize raw transcripts into the locked flat schema."""

from typing import Any, Dict, List


class TranscriptNormalizer:
    @staticmethod
    def normalize(raw_transcript: Any) -> List[Dict[str, Any]]:
        normalized = []
        for idx, item in enumerate(raw_transcript):
            if hasattr(item, "get"):
                text = item.get("text", "")
                start = item.get("start", 0.0)
                duration = item.get("duration", 0.0)
            else:
                text = getattr(item, "text", "")
                start = getattr(item, "start", 0.0)
                duration = getattr(item, "duration", 0.0)

            normalized.append(
                {
                    "i": idx,
                    "text": (text or "").strip(),
                    "start": float(start or 0.0),
                    "duration": float(duration or 0.0),
                }
            )
        return normalized

    @staticmethod
    def build_artifact(video_id: str, node_id: str, node_title: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            "video_id": video_id,
            "node_id": node_id,
            "node_title": node_title,
            "items": items,
        }

