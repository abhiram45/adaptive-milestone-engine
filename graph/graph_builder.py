"""Helpers for transforming the learning path into renderable graph data."""

from typing import Any, Dict


def build_graph_payload(learning_path: Dict[str, Any]) -> Dict[str, Any]:
    """Return graph-ready nodes, edges, and ordering metadata."""
    raise NotImplementedError

