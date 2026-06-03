"""Generate one `node.json` per learning-path node."""

from typing import Any, Dict


def generate_node_content(topic: str, difficulty: int, node: Dict[str, Any], prereq_titles: list[str]) -> Dict[str, Any]:
    """Generate the rich node-level teaching artifact."""
    raise NotImplementedError

