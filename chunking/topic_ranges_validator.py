"""Validate topic ranges against normalized transcript indices."""

from typing import Any, Dict, List


class TopicRangesValidationError(Exception):
    pass


class TopicRangesValidator:
    @staticmethod
    def validate(topic_ranges: List[Dict[str, Any]], normalized_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        errors = []

        if not topic_ranges:
            errors.append("topic_ranges is empty")

        max_index = len(normalized_items) - 1
        covered = []

        prev_end = -1
        for idx, topic in enumerate(topic_ranges):
            for key in ["topic_id", "topic", "i_start", "i_end"]:
                if key not in topic:
                    errors.append(f"Missing key '{key}' in topic_ranges[{idx}]")
                    continue

            i_start = topic.get("i_start")
            i_end = topic.get("i_end")

            if not isinstance(i_start, int) or not isinstance(i_end, int):
                errors.append(f"Invalid range types in topic_ranges[{idx}]")
                continue

            if i_start > i_end:
                errors.append(f"i_start > i_end in topic_ranges[{idx}]")

            if i_start < 0 or i_end > max_index:
                errors.append(f"Out-of-bounds range in topic_ranges[{idx}]")

            if i_start <= prev_end:
                errors.append(f"Overlapping or unordered ranges at topic_ranges[{idx}]")

            prev_end = i_end
            covered.extend(range(i_start, i_end + 1))

        expected = list(range(0, max_index + 1))
        if covered != expected:
            errors.append("Ranges do not cover all indices exactly once")

        return {
            "ok": len(errors) == 0,
            "errors": errors,
            "num_topics": len(topic_ranges),
            "max_index": max_index,
        }

    @staticmethod
    def raise_if_invalid(report: Dict[str, Any]) -> None:
        if not report["ok"]:
            raise TopicRangesValidationError("; ".join(report["errors"]))

