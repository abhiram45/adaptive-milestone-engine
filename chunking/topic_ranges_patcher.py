"""Patch malformed or incomplete topic ranges deterministically."""

from typing import Any, Dict, List


class TopicRangesPatcher:
    @staticmethod
    def patch(topic_ranges: List[Dict[str, Any]], normalized_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not topic_ranges:
            return {
                "patched": False,
                "patches": ["No topic ranges to patch"],
                "topic_ranges": topic_ranges,
            }

        max_index = len(normalized_items) - 1
        patched = []
        patches = []

        for idx, topic in enumerate(topic_ranges):
            t = dict(topic)
            if idx == 0 and t["i_start"] != 0:
                patches.append(f"Adjusted first topic i_start from {t['i_start']} to 0")
                t["i_start"] = 0

            if idx > 0:
                prev_end = patched[-1]["i_end"]
                expected_start = prev_end + 1
                if t["i_start"] != expected_start:
                    patches.append(
                        f"Adjusted topic {t['topic_id']} i_start from {t['i_start']} to {expected_start}"
                    )
                    t["i_start"] = expected_start

            patched.append(t)

        if patched[-1]["i_end"] != max_index:
            patches.append(
                f"Adjusted last topic i_end from {patched[-1]['i_end']} to {max_index}"
            )
            patched[-1]["i_end"] = max_index

        return {
            "patched": len(patches) > 0,
            "patches": patches,
            "topic_ranges": patched,
        }
