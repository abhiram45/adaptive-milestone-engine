"""Export slide content from `node.json`."""

import json
from pathlib import Path
from typing import Any, Dict


class SlideExporter:
    @staticmethod
    def build_slide_artifact(node_json: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "node_id": node_json["node_id"],
            "title": node_json["title"],
            "slides": node_json["slide_deck"]["slides"],
        }

    @staticmethod
    def save(slide_artifact: Dict[str, Any], path: str) -> None:
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(slide_artifact, f, indent=2, ensure_ascii=False)

