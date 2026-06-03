#!/usr/bin/env python3
"""Smoke test one sample node (N01) using committed artifacts — no LLM/API calls."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from adaptive.threshold_updater import ThresholdUpdater
from chunking.topic_ranges_parser import TopicRangesParser
from chunking.topic_ranges_validator import TopicRangesValidator
from graph.graph_validator import GraphValidator
from youtube.transcript_normalizer import TranscriptNormalizer

NODE_ID = "N01"
PASS = 0
FAIL = 0


def check(name: str, ok: bool, detail: str = "") -> None:
    global PASS, FAIL
    if ok:
        PASS += 1
        print(f"  OK  {name}")
    else:
        FAIL += 1
        print(f"  FAIL {name}" + (f" — {detail}" if detail else ""))


def main() -> int:
    print(f"Sample test: node {NODE_ID} (Neural Networks path)\n")

    # 1. Learning path graph
    lp_path = ROOT / "data/intermediate/learning_paths/learning_path.json"
    learning_path = json.loads(lp_path.read_text(encoding="utf-8"))
    try:
        GraphValidator.validate_learning_path(learning_path)
        check("learning_path validates", True)
    except Exception as e:
        check("learning_path validates", False, str(e))

    node = next((n for n in learning_path["nodes"] if n["id"] == NODE_ID), None)
    check(f"node {NODE_ID} in learning path", node is not None)

    # 2. Generated node artifact
    node_path = ROOT / f"data/intermediate/nodes/{NODE_ID}.json"
    node_json = json.loads(node_path.read_text(encoding="utf-8"))
    slides = (node_json.get("slide_deck") or {}).get("slides") or []
    check("node JSON has slide_deck", len(slides) >= 1)
    check("node title matches path", node_json.get("title") == node["title"])

    # 3. Transcript normalizer (inline sample)
    raw = [{"text": " hello ", "start": 1.0, "duration": 2.5}]
    norm = TranscriptNormalizer.normalize(raw)
    check(
        "transcript normalizer",
        norm == [{"i": 0, "text": "hello", "start": 1.0, "duration": 2.5}],
    )

    # 4. Topic ranges: parse model output + validate against transcript
    raw_model = (ROOT / f"data/intermediate/chunk_ranges/{NODE_ID}_model_output_raw.txt").read_text(
        encoding="utf-8"
    )
    transcript = json.loads(
        (ROOT / f"data/intermediate/transcripts/{NODE_ID}_normalized_input.json").read_text(
            encoding="utf-8"
        )
    )
    items = transcript["items"]

    try:
        parsed = TopicRangesParser.parse(raw_model)
        check("topic ranges parse", len(parsed) >= 1, f"{len(parsed)} topics")
    except Exception as e:
        check("topic ranges parse", False, str(e))
        parsed = []

    if parsed:
        result = TopicRangesValidator.validate(parsed, items)
        check("topic ranges validate vs transcript", result.get("ok") is True, str(result.get("errors")))

    saved_ranges = json.loads(
        (ROOT / f"data/intermediate/chunk_ranges/{NODE_ID}_topics_ranges.json").read_text(encoding="utf-8")
    )
    check("saved topic ranges count", len(saved_ranges) == 5)

    # 5. Adaptive threshold (one score sample)
    update = ThresholdUpdater.update_difficulty(old_difficulty=7, post_score=6.0, threshold=6.0)
    check("threshold update at boundary", update["new_difficulty"] == 8)

    print(f"\n{'=' * 40}")
    print(f"Results: {PASS} passed, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
