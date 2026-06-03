"""Fetch transcripts for selected YouTube videos with translation support and source logging."""

from typing import Any, Dict, List
from youtube_transcript_api import YouTubeTranscriptApi


class TranscriptFetcher:
    @staticmethod
    def fetch(video_id: str) -> Dict[str, Any]:
        # Instantiate the API object
        api = YouTubeTranscriptApi()
        
        # Layer 1: Attempt to fetch native English transcript (manual or auto)
        try:
            transcript = api.fetch(
                video_id,
                languages=["en", "en-US"]
            )
            return {
                "transcript": transcript,
                "source_info": "native"
            }
        except Exception as e_native:
            print(f"[TranscriptFetcher] Native English transcript failed for {video_id}: {e_native}")
            
            # Fallback: Find any available transcript and translate it to English on the fly
            try:
                print(f"[TranscriptFetcher] Attempting list translation fallback for {video_id}...")
                transcript_list = api.list(video_id)
                
                # Fetch first available transcript and translate to English
                for item in transcript_list:
                    translated = item.translate("en")
                    return {
                        "transcript": translated.fetch(),
                        "source_info": "translated"
                    }
            except Exception as e_fallback:
                raise RuntimeError(
                    f"No translatable captions found for video {video_id}. "
                    f"Native error: {e_native}. Translation error: {e_fallback}"
                )
