"""Ask the model for topic titles and transcript index ranges only."""

from typing import Any, Dict, List

from config.settings import TOPIC_RANGE_MAX_TOKENS
from llm.qwen_client import QwenClient


class TopicRangesGenerator:
    def __init__(self, client: QwenClient) -> None:
        self.client = client

    def generate_raw_output(self, messages: List[Dict[str, str]]) -> str:
        return self.client.chat(
            messages=messages,
            temperature=0.0,
            max_tokens=TOPIC_RANGE_MAX_TOKENS,
            strip_think=True,
        )

