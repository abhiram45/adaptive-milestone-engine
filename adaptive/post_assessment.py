"""Create branch-aware post-course assessment context."""

import json
from pathlib import Path
from typing import Any, Dict, List


class PostAssessmentContextBuilder:
    @staticmethod
    def _load_json(path: str) -> Dict[str, Any]:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def build_from_generated(manifest_path: str) -> str:
        manifest = PostAssessmentContextBuilder._load_json(manifest_path)

        chunks = []
        for node in manifest.get("nodes", []):
            narration_path = node.get("narration_path")
            if not narration_path:
                continue

            narration = PostAssessmentContextBuilder._load_json(narration_path)
            title = narration.get("title", "")
            segments = narration.get("segments", [])

            text = " ".join(seg.get("text", "") for seg in segments)
            chunks.append(f"Node: {title}\n{text}")

        return "\n\n".join(chunks)

    @staticmethod
    def build_from_youtube(manifest_path: str) -> str:
        manifest = PostAssessmentContextBuilder._load_json(manifest_path)

        chunks = []
        for node in manifest.get("nodes", []):
            topics_path = node.get("topics_path")
            if not topics_path:
                continue

            topics = PostAssessmentContextBuilder._load_json(topics_path)

            topic_blocks = []
            for t in topics:
                topic_title = t.get("topic", "")
                items = t.get("items", [])
                text = " ".join(item.get("text", "") for item in items)
                topic_blocks.append(f"Topic: {topic_title}\n{text}")

            node_title = node.get("node_title", "")
            chunks.append(f"Node: {node_title}\n" + "\n\n".join(topic_blocks))

        return "\n\n".join(chunks)

