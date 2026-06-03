"""Parse range-only model output into structured JSON."""

import json
import re
from typing import Any, Dict, List


class TopicRangesParseError(Exception):
    pass


class TopicRangesTruncatedOutputError(TopicRangesParseError):
    pass


class TopicRangesParser:
    @staticmethod
    def _looks_truncated(text: str) -> bool:
        text = text.strip()
        if not text:
            return True

        open_braces = text.count("{")
        close_braces = text.count("}")
        open_brackets = text.count("[")
        close_brackets = text.count("]")

        if open_braces != close_braces:
            return True
        if open_brackets != close_brackets:
            return True

        if re.search(r'"\s*:\s*$', text):
            return True

        return False

    @staticmethod
    def parse(text: str) -> List[Dict[str, Any]]:
        text = (text or "").strip()

        if TopicRangesParser._looks_truncated(text):
            raise TopicRangesTruncatedOutputError("Model output appears truncated or incomplete.")

        try:
            data = json.loads(text)
            if isinstance(data, dict) and "topics" in data and isinstance(data["topics"], list):
                return data["topics"]
            if isinstance(data, list):
                return data
        except json.JSONDecodeError as e:
            raise TopicRangesParseError(f"JSON decode failed: {e}") from e

        obj_match = re.search(r"(\{.*\})", text, flags=re.DOTALL)
        if obj_match:
            try:
                data = json.loads(obj_match.group(1))
                if isinstance(data, dict) and "topics" in data and isinstance(data["topics"], list):
                    return data["topics"]
            except json.JSONDecodeError as e:
                raise TopicRangesParseError(f"Object JSON decode failed: {e}") from e

        arr_match = re.search(r"(\[.*\])", text, flags=re.DOTALL)
        if arr_match:
            try:
                data = json.loads(arr_match.group(1))
                if isinstance(data, list):
                    return data
            except json.JSONDecodeError as e:
                raise TopicRangesParseError(f"Array JSON decode failed: {e}") from e

        raise TopicRangesParseError("No valid topic JSON found in model output.")

