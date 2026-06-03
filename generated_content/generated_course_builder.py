"""Assemble generated learning assets into a course manifest."""

import json
from pathlib import Path
from typing import Any, Dict, List


class GeneratedCourseBuilder:
    @staticmethod
    def build_manifest(
        topic: str,
        selected_branch: str,
        node_entries: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        return {
            "topic": topic,
            "selected_branch": selected_branch,
            "mode": "generated_content",
            "nodes": node_entries,
        }

    @staticmethod
    def save(manifest: Dict[str, Any], path: str) -> None:
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
