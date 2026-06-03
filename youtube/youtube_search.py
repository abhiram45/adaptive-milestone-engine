"""Search YouTube by node title."""

import os
from typing import Any, Dict, List, Optional

import requests

from config.settings import YOUTUBE_API_KEY, YOUTUBE_MAX_CANDIDATES


class YouTubeSearch:
    SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"

    def __init__(self, api_key: Optional[str] = None) -> None:
        self.api_key = api_key or os.getenv("YOUTUBE_API_KEY") or YOUTUBE_API_KEY
        if not self.api_key:
            raise ValueError("YOUTUBE_API_KEY is not set.")

    def search_videos(self, query: str, max_results: int = YOUTUBE_MAX_CANDIDATES) -> List[Dict[str, Any]]:
        params = {
            "part": "snippet",
            "q": query,
            "type": "video",
            "maxResults": max_results,
            "key": self.api_key,
        }
        resp = requests.get(self.SEARCH_URL, params=params, timeout=60)
        resp.raise_for_status()
        data = resp.json()

        results = []
        for item in data.get("items", []):
            vid = item["id"].get("videoId")
            if not vid:
                continue
            results.append(
                {
                    "video_id": vid,
                    "title": item["snippet"]["title"],
                    "description": item["snippet"].get("description", ""),
                    "channel_title": item["snippet"].get("channelTitle", ""),
                    "published_at": item["snippet"].get("publishedAt"),
                }
            )
        return results

