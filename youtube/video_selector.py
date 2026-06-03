"""Pick a single candidate video per node."""

from typing import Any, Dict, List


class VideoSelector:
    @staticmethod
    def sort_candidates_by_viewcount(candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return sorted(candidates, key=lambda x: int(x.get("viewCount", 0)), reverse=True)

    @staticmethod
    def build_candidates_artifact(node_id: str, node_title: str, candidates: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            "node_id": node_id,
            "node_title": node_title,
            "candidates": candidates,
        }

    @staticmethod
    def build_selected_video_artifact(node_id: str, node_title: str, selected_video: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "node_id": node_id,
            "node_title": node_title,
            "selected_video": selected_video,
        }

