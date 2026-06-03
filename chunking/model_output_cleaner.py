"""Remove think tags and isolate clean model text."""

import re

class ModelOutputCleaner:
    @staticmethod
    def clean(text: str) -> str:
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE)
        return text.strip()

