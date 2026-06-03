"""Validate `node.json` artifacts."""

from typing import Any, Dict, List, Set


class NodeValidationError(Exception):
    pass


class NodeValidator:
    @staticmethod
    def _require_keys(obj: Dict[str, Any], keys: List[str], context: str) -> None:
        for key in keys:
            if key not in obj:
                raise NodeValidationError(f"Missing key '{key}' in {context}")

    @staticmethod
    def validate_node(data: Dict[str, Any], expected_node: Dict[str, Any]) -> None:
        NodeValidator._require_keys(
            data,
            [
                "node_id",
                "title",
                "one_line_goal",
                "section_writeup_md",
                "misconceptions",
                "worked_examples",
                "slide_deck",
                "narration",
            ],
            "node",
        )

        if data["node_id"] != expected_node["id"]:
            raise NodeValidationError(
                f"node_id mismatch: expected {expected_node['id']}, got {data['node_id']}"
            )

        if data["title"] != expected_node["title"]:
            raise NodeValidationError(
                f"title mismatch: expected '{expected_node['title']}', got '{data['title']}'"
            )

        if data["one_line_goal"] != expected_node["one_line_goal"]:
            raise NodeValidationError(
                "one_line_goal mismatch with learning_path.json"
            )

        if not isinstance(data["section_writeup_md"], str) or not data["section_writeup_md"].strip():
            raise NodeValidationError("section_writeup_md must be a non-empty string")

        if not isinstance(data["misconceptions"], list):
            raise NodeValidationError("misconceptions must be a list")

        for i, item in enumerate(data["misconceptions"]):
            NodeValidator._require_keys(item, ["title", "correction"], f"misconceptions[{i}]")

        if not isinstance(data["worked_examples"], list):
            raise NodeValidationError("worked_examples must be a list")

        for i, item in enumerate(data["worked_examples"]):
            NodeValidator._require_keys(item, ["title", "problem", "solution"], f"worked_examples[{i}]")

        slide_deck = data["slide_deck"]
        NodeValidator._require_keys(slide_deck, ["slides"], "slide_deck")

        slides = slide_deck["slides"]
        if not isinstance(slides, list) or not slides:
            raise NodeValidationError("slide_deck.slides must be a non-empty list")

        slide_ids: Set[str] = set()
        for i, slide in enumerate(slides):
            NodeValidator._require_keys(
                slide,
                ["slide_id", "title", "bullets", "speaker_notes"],
                f"slide[{i}]",
            )
            sid = slide["slide_id"]
            if sid in slide_ids:
                raise NodeValidationError(f"Duplicate slide_id: {sid}")
            slide_ids.add(sid)

            if not isinstance(slide["bullets"], list) or not slide["bullets"]:
                raise NodeValidationError(f"slide {sid} must have non-empty bullets list")

        narration = data["narration"]
        NodeValidator._require_keys(narration, ["segments"], "narration")

        segments = narration["segments"]
        if not isinstance(segments, list) or not segments:
            raise NodeValidationError("narration.segments must be a non-empty list")

        segment_ids: Set[str] = set()
        referenced_slide_ids: Set[str] = set()

        for i, seg in enumerate(segments):
            NodeValidator._require_keys(
                seg,
                ["segment_id", "slide_id", "text"],
                f"segment[{i}]",
            )

            seg_id = seg["segment_id"]
            if seg_id in segment_ids:
                raise NodeValidationError(f"Duplicate segment_id: {seg_id}")
            segment_ids.add(seg_id)

            slide_id = seg["slide_id"]
            if slide_id not in slide_ids:
                raise NodeValidationError(
                    f"segment {seg_id} references unknown slide_id {slide_id}"
                )

            if not isinstance(seg["text"], str) or not seg["text"].strip():
                raise NodeValidationError(f"segment {seg_id} text must be non-empty")

            referenced_slide_ids.add(slide_id)

        if referenced_slide_ids != slide_ids:
            raise NodeValidationError(
                f"Not all slides are covered by narration. "
                f"Slides={slide_ids}, Referenced={referenced_slide_ids}"
            )
