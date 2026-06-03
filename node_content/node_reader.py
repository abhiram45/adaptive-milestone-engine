"""Read convenience fields from `node.json`."""

from typing import Any, Dict


def get_slide_deck(node_json: Dict[str, Any]) -> Dict[str, Any]:
    """Return slide deck payload from a node artifact."""
    return node_json.get("slide_deck", {})


def get_narration(node_json: Dict[str, Any]) -> Dict[str, Any]:
    """Return narration payload from a node artifact."""
    return node_json.get("narration", {})

