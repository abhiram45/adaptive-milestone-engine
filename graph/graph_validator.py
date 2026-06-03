"""Validate `learning_path.json`."""

from typing import Any, Dict, List, Set


class GraphValidationError(Exception):
    pass


class GraphValidator:
    @staticmethod
    def _require_keys(obj: Dict[str, Any], keys: List[str], context: str) -> None:
        for key in keys:
            if key not in obj:
                raise GraphValidationError(f"Missing key '{key}' in {context}")

    @staticmethod
    def validate_learning_path(data: Dict[str, Any]) -> None:
        # GraphValidator._require_keys(
        #     data,
        #     ["topic", "difficulty", "audience", "assumptions", "nodes", "edges", "suggested_order"],
        #     "learning_path",
        # )
        GraphValidator._require_keys(
            data,
            ["topic", "current_level", "target_level", "nodes", "edges", "suggested_order"],
            "learning_path",
        )

        if not isinstance(data["nodes"], list) or not data["nodes"]:
            raise GraphValidationError("'nodes' must be a non-empty list")

        if not isinstance(data["edges"], list):
            raise GraphValidationError("'edges' must be a list")

        if not isinstance(data["suggested_order"], list) or not data["suggested_order"]:
            raise GraphValidationError("'suggested_order' must be a non-empty list")

        node_ids: Set[str] = set()

        for i, node in enumerate(data["nodes"]):
            # GraphValidator._require_keys(
            #     node,
            #     ["id", "title", "one_line_goal", "difficulty", "prereqs"],
            #     f"node[{i}]",
            # )
            GraphValidator._require_keys(
                node,
                ["id", "title", "one_line_goal", "prereqs"],
                f"node[{i}]",
            )

            node_id = node["id"]
            if node_id in node_ids:
                raise GraphValidationError(f"Duplicate node id: {node_id}")

            node_ids.add(node_id)

            if not isinstance(node["prereqs"], list):
                raise GraphValidationError(f"'prereqs' must be a list in node {node_id}")

        for i, edge in enumerate(data["edges"]):
            GraphValidator._require_keys(edge, ["from", "to"], f"edge[{i}]")

            if edge["from"] not in node_ids:
                raise GraphValidationError(f"Edge source not found: {edge['from']}")
            if edge["to"] not in node_ids:
                raise GraphValidationError(f"Edge target not found: {edge['to']}")

        suggested = data["suggested_order"]
        if set(suggested) != node_ids:
            raise GraphValidationError(
                "'suggested_order' must contain exactly all node ids once"
            )

        # Validate prereqs exist
        for node in data["nodes"]:
            for prereq in node["prereqs"]:
                if prereq not in node_ids:
                    raise GraphValidationError(
                        f"Node {node['id']} has unknown prereq {prereq}"
                    )

        # Validate edges match prereqs
        expected_edges = set()
        for node in data["nodes"]:
            for prereq in node["prereqs"]:
                expected_edges.add((prereq, node["id"]))

        actual_edges = {(edge["from"], edge["to"]) for edge in data["edges"]}

        if expected_edges != actual_edges:
            raise GraphValidationError(
                f"Edges do not match prereqs. Expected={expected_edges}, Actual={actual_edges}"
            )

        # Validate topological order against prereqs
        position = {node_id: idx for idx, node_id in enumerate(suggested)}
        for node in data["nodes"]:
            for prereq in node["prereqs"]:
                if position[prereq] > position[node["id"]]:
                    raise GraphValidationError(
                        f"Invalid suggested_order: prereq {prereq} appears after {node['id']}"
                    )

