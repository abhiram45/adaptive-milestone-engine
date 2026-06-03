import json
import os
import re
from typing import Any, Dict, List, Optional

import requests

from dotenv import load_dotenv
load_dotenv()

class QwenClient:
    def __init__(
        self,
        base_url: Optional[str] = None,
        model_name: Optional[str] = None,
        api_key: Optional[str] = None,
        timeout: int = 300,
    ) -> None:
        self.base_url = base_url or os.getenv("QWEN_BASE_URL", "").rstrip("/")
        self.model_name = model_name or os.getenv("QWEN_MODEL_NAME", "Qwen3-4B-Instruct")
        self.api_key = api_key or os.getenv("QWEN_API_KEY")
        self.timeout = timeout

        if not self.base_url:
            raise ValueError("QWEN_BASE_URL is not set.")

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.0,
        max_tokens: int = 2000,
        strip_think: bool = True,
    ) -> str:
        url = f"{self.base_url}/chat/completions"

        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        payload = {
            "model": self.model_name,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "extra_body": {"enable_thinking": False},
        }

        response = requests.post(url, headers=headers, json=payload, timeout=self.timeout)
        response.raise_for_status()

        data = response.json()
        content = data["choices"][0]["message"]["content"]

        if strip_think:
            content = self.remove_think_tags(content)

        return content.strip()

    @staticmethod
    def remove_think_tags(text: str) -> str:
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE)
        return text.strip()

    @staticmethod
    def extract_think_tags(text: str) -> str:
        match = re.search(r"<think>(.*?)</think>", text, flags=re.DOTALL | re.IGNORECASE)
        return match.group(1).strip() if match else ""

    @staticmethod
    def extract_first_json(text: str) -> Any:
        text = (text or "").strip()

        try:
            return json.loads(text)
        except Exception:
            pass

        match = re.search(r"(\{.*\}|\[.*\])", text, flags=re.DOTALL)
        if not match:
            raise ValueError("No JSON found in model output.")

        return json.loads(match.group(1))

    def chat_json(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.0,
        max_tokens: int = 2000,
    ) -> Any:
        last_exc = None
        for attempt in range(3):
            try:
                current_temp = temperature if attempt == 0 else min(0.7, temperature + 0.2 * attempt)
                text = self.chat(
                    messages=messages,
                    temperature=current_temp,
                    max_tokens=max_tokens,
                    strip_think=True,
                )
                return self.extract_first_json(text)
            except Exception as e:
                last_exc = e
                print(f"[QwenClient] chat_json failed on attempt {attempt + 1} with error: {e}", flush=True)
        
        raise last_exc

    def chat_debug(self, messages: List[Dict[str, str]], temperature: float = 0.0, max_tokens: int = 2000) -> dict:
        raw_text = self.chat(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            strip_think=False,
        )
        reasoning = self.extract_think_tags(raw_text)
        clean_text = self.remove_think_tags(raw_text)
        
        json_obj = None
        error = None
        
        try:
            json_obj = self.extract_first_json(clean_text)
        except Exception as e:
            error = str(e)
            
        return {
            "json": json_obj,
            "reasoning": reasoning,
            "raw_text": clean_text,
            "error": error
        }