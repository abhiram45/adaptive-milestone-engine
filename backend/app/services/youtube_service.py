import json
import os
from pathlib import Path
import threading

_generation_lock = threading.Lock()

def load_youtube_manifest(path) -> dict:
    learning_path_file = Path("data/intermediate/learning_paths/learning_path.json")
    manifest_file = Path(path)
    
    # Check if a new learning path has been generated since the last manifest build
    if learning_path_file.exists():
        with _generation_lock:
            should_regenerate = (
                not manifest_file.exists() or
                learning_path_file.stat().st_mtime > manifest_file.stat().st_mtime
            )
            if should_regenerate:
                print("[YouTube Service] New learning path detected. Regenerating YouTube curation...", flush=True)
                try:
                    # Run YouTube Curation Stage
                    from pipeline.run_youtube_branch import main as run_youtube_branch
                    run_youtube_branch()
                    
                    print("[YouTube Service] Dynamic YouTube course generation completed successfully!", flush=True)
                except Exception as e:
                    print(f"[YouTube Service] Error during dynamic compilation: {e}", flush=True)
                
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_youtube_node(manifest: dict, node_id: str) -> dict:
    for node in manifest.get("nodes", []):
        if node["node_id"] == node_id:
            # Check if this node fell back to generated slides
            if node.get("source_type") == "slides_fallback":
                with open(node["slides_path"], "r", encoding="utf-8") as f:
                    slides_data = json.load(f)
                with open(node["narration_path"], "r", encoding="utf-8") as f:
                    narration_data = json.load(f)
                
                return {
                    "node_id": node_id,
                    "node_title": node.get("node_title", node.get("title", "")),
                    "source_type": "slides_fallback",
                    "slides": slides_data.get("slides", []),
                    "narration_segments": narration_data.get("segments", []),
                    "audio_segments": node.get("audio_segments", []),
                    "subtitle_path": node.get("subtitle_path"),
                }

            # Normal youtube video source
            with open(node["topics_path"], "r", encoding="utf-8") as f:
                topics_data = json.load(f)

            if not topics_data:
                raise ValueError(f"No topics found for node {node_id}")

            first = topics_data[0]

            video_id = first["video_id"]
            node_title = first["node_title"]

            chunks = []
            for topic in topics_data:
                chunks.append(
                    {
                        "topic_id": topic["topic_id"],
                        "title": topic["topic"],
                        "start": topic["topic_start"],
                        "end": topic["topic_end"],
                    }
                )

            return {
                "node_id": node_id,
                "node_title": node_title,
                "source_type": "youtube",
                "video_id": video_id,
                "video_url": f"https://www.youtube.com/watch?v={video_id}",
                "chunks": chunks,
            }

    raise ValueError(f"YouTube node not found: {node_id}")