"""Fetch metadata for candidate YouTube videos."""

import os
from typing import Any, Dict, List, Optional

import requests

from config.settings import YOUTUBE_API_KEY


class YouTubeMetadata:
    VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"

    def __init__(self, api_key: Optional[str] = None) -> None:
        self.api_key = api_key or os.getenv("YOUTUBE_API_KEY") or YOUTUBE_API_KEY
        if not self.api_key:
            raise ValueError("YOUTUBE_API_KEY is not set.")

    def fetch_video_metadata(self, video_ids: List[str]) -> List[Dict[str, Any]]:
        if not video_ids:
            return []

        params = {
            "part": "snippet,contentDetails,statistics",
            "id": ",".join(video_ids),
            "key": self.api_key,
        }
        resp = requests.get(self.VIDEOS_URL, params=params, timeout=60)
        resp.raise_for_status()
        data = resp.json()

        items = []
        for item in data.get("items", []):
            stats = item.get("statistics", {})
            snippet = item.get("snippet", {})
            content_details = item.get("contentDetails", {})

            items.append(
                {
                    "video_id": item["id"],
                    "title": snippet.get("title", ""),
                    "description": snippet.get("description", ""),
                    "channel_title": snippet.get("channelTitle", ""),
                    "published_at": snippet.get("publishedAt"),
                    "duration": content_details.get("duration"),
                    "viewCount": int(stats.get("viewCount", 0)),
                    "likeCount": int(stats.get("likeCount", 0)) if "likeCount" in stats else None,
                    "commentCount": int(stats.get("commentCount", 0)) if "commentCount" in stats else None,
                    "url": f"https://www.youtube.com/watch?v={item['id']}",
                }
            )
        return items

