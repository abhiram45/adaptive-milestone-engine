"""Derive enriched `topics.json` from ranges and normalized transcript items."""

from typing import Any, Dict, List


class TopicsDeriver:
    @staticmethod
    def derive(
        video_id: str,
        node_id: str,
        node_title: str,
        topic_ranges: List[Dict[str, Any]],
        normalized_items: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        topics = []

        for topic in topic_ranges:
            i_start = topic["i_start"]
            i_end = topic["i_end"]
            items = normalized_items[i_start : i_end + 1]

            topic_start = items[0]["start"]
            last = items[-1]
            topic_end = last["start"] + last["duration"]

            topics.append(
                {
                    "video_id": video_id,
                    "node_id": node_id,
                    "node_title": node_title,
                    "topic_id": topic["topic_id"],
                    "topic": topic["topic"],
                    "items": items,
                    "topic_start": topic_start,
                    "topic_end": topic_end,
                }
            )

        return topics

