"""Build prompts for range-only transcript chunking."""

import json
from typing import Any, Dict, List, Optional


def build_prompt_payload_ranges(
    segments: List[Dict[str, Any]],
) -> Dict[str, Any]:
    n = len(segments)

    rules = [
        "Return ONLY valid JSON. No markdown, no explanations.",
        "No chain-of-thought. Do not explain your reasoning. Output final JSON immediately.",
        "You MUST segment the transcript into topics using natural topic shifts in the transcript content.",
        "Do NOT force a specific number of topics.",
        "Do NOT try to make topics equal in size.",
        "Prefer meaningful conceptual boundaries over uniform lengths.",
        "Create a new topic only when there is a real topic shift.",
        "Avoid overly tiny topics unless the transcript clearly changes topic quickly.",
        "IMPORTANT: The schema example below contains placeholder values. DO NOT copy any numbers from the example.",
        "You must COMPUTE the boundaries from the input transcript.",
        'Output exactly this structure: {"topics": [...]}',
        "Each topic must include: topic_id, topic, i_start, i_end.",
        "i_start and i_end are inclusive integer indices into the input list.",
        f"The input has N={n} items, with indices 0..{n-1}.",
        "The topic ranges must form a complete contiguous partition of the index space:",
        " - The first topic must have i_start = 0.",
        " - The last topic must have i_end = N-1.",
        " - For every consecutive pair of topics: next.i_start MUST equal prev.i_end + 1.",
        " - Ranges must be strictly increasing and non-overlapping.",
        " - The combined topic ranges must cover all indices exactly once.",
        "Use short, clear topic titles.",
    ]

    schema = {
        "topics": [
            {
                "topic_id": "T01",
                "topic": "short title",
                "i_start": "<int 0..N-1>",
                "i_end": "<int i_start..N-1>",
            }
        ]
    }

    return {
        "task": "Segment transcript indices into topics using natural topic shifts.",
        "rules": rules,
        "output_schema": schema,
        "N": n,
        "input_transcript": segments,
    }


class TopicRangePromptBuilder:
    @staticmethod
    def build_messages(
        segments: List[Dict[str, Any]],
        domain_hint: Optional[str] = None,
    ) -> List[Dict[str, str]]:
        system = (
            "You are a transcript chaptering engine. "
            "You MUST output ONLY valid JSON matching the provided schema. "
            "No extra keys. No markdown."
        )

        if domain_hint:
            system += f"\nDomain hint: {domain_hint}"

        payload = build_prompt_payload_ranges(segments=segments)

        return [
            {"role": "system", "content": system},
            {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
        ]