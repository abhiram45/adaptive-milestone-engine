"""Read and inspect learning-path artifacts."""

from typing import Any, Dict


def get_nodes(learning_path: Dict[str, Any]) -> list[Dict[str, Any]]:
    """Return the node list from `learning_path.json`."""
    return learning_path.get("nodes", [])

