import json
import os
from pathlib import Path
import threading

_generation_lock = threading.Lock()

def load_generated_manifest(path) -> dict:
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
                print("[Generated Service] New learning path detected. Regenerating AI slides...", flush=True)
                try:
                    # Run Generated Course Stage
                    from pipeline.run_generated_branch import main as run_generated_branch
                    run_generated_branch()
                    
                    print("[Generated Service] Dynamic AI slide generation completed successfully!", flush=True)
                except Exception as e:
                    print(f"[Generated Service] Error during dynamic compilation: {e}", flush=True)
                
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_generated_node(manifest: dict, node_id: str) -> dict:
    for node in manifest.get("nodes", []):
        if node["node_id"] == node_id:
            with open(node["slides_path"], "r", encoding="utf-8") as f:
                slides_data = json.load(f)

            with open(node["narration_path"], "r", encoding="utf-8") as f:
                narration_data = json.load(f)

            return {
                "node_id": node["node_id"],
                "title": node["title"],
                "slides": slides_data.get("slides", []),
                "narration_segments": narration_data.get("segments", []),
                "audio_segments": node.get("audio_segments", []),
                "subtitle_path": node.get("subtitle_path"),
            }

    raise ValueError(f"Generated node not found: {node_id}")