"""Stage 5B runner: YouTube chunking branch with Layer 1, 2, 3 fallbacks and persistent generation log."""

import json
from pathlib import Path
import datetime

from adaptive.learner_state_manager import LearnerStateManager
from chunking.chunk_course_builder import ChunkCourseBuilder
from chunking.model_output_cleaner import ModelOutputCleaner
from chunking.model_prompt_builder import TopicRangePromptBuilder
from chunking.topic_ranges_parser import (
    TopicRangesParser,
    TopicRangesParseError,
    TopicRangesTruncatedOutputError,
)
from chunking.topic_ranges_patcher import TopicRangesPatcher
from chunking.topic_ranges_validator import (
    TopicRangesValidationError,
    TopicRangesValidator,
)
from chunking.topics_deriver import TopicsDeriver
from config.settings import (
    CHUNK_RANGES_DIR,
    CHUNKS_DIR,
    SELECTED_VIDEOS_DIR,
    TOPIC_RANGE_MAX_RETRIES,
    TRANSCRIPTS_DIR,
    YOUTUBE_CANDIDATES_DIR,
    YOUTUBE_COURSE_MANIFEST_PATH,
    NODES_DIR,
    SLIDES_DIR,
    NARRATION_DIR,
    AUDIO_DIR,
    SUBTITLES_DIR,
    AMY_MODEL_PATH,
)
from generated_content.slide_exporter import SlideExporter
from generated_content.narration_exporter import NarrationExporter
from generated_content.tts_amy import AmyTTS
from generated_content.subtitle_builder import SubtitleBuilder
from llm.qwen_client import QwenClient
from llm.topic_ranges_generator import TopicRangesGenerator
from youtube.transcript_fetcher import TranscriptFetcher
from youtube.transcript_normalizer import TranscriptNormalizer
from youtube.video_selector import VideoSelector
from youtube.youtube_metadata import YouTubeMetadata
from youtube.youtube_search import YouTubeSearch

LEARNER_STATE_PATH = "data/intermediate/learner_state/learner_state.json"
LEARNING_PATH_PATH = "data/intermediate/learning_paths/learning_path.json"


def load_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(data, path: str) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def save_text(text: str, path: str) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")


def main() -> None:
    learner_state = LearnerStateManager.load(LEARNER_STATE_PATH)
    if learner_state.get("selected_branch") != "youtube":
        raise RuntimeError(
            f"Selected branch is '{learner_state.get('selected_branch')}', not 'youtube'."
        )

    learning_path = load_json(LEARNING_PATH_PATH)
    topic = learning_path["topic"]
    nodes = learning_path["nodes"]

    yt_search = YouTubeSearch()
    yt_meta = YouTubeMetadata()
    client = QwenClient()
    ranges_gen = TopicRangesGenerator(client)

    node_entries = []
    generation_logs = []

    for node in nodes:
        node_id = node["id"]
        node_title = node["title"]

        print(f"\n=== Processing YouTube branch for {node_id} - {node_title} ===")

        # ------------------------------------------------------------
        # Step 1: Search YouTube candidates (Primary search)
        # ------------------------------------------------------------
        search_results = yt_search.search_videos(node_title)
        video_ids = [x["video_id"] for x in search_results]

        metadata = yt_meta.fetch_video_metadata(video_ids)
        sorted_candidates = VideoSelector.sort_candidates_by_viewcount(metadata)

        candidates_artifact = VideoSelector.build_candidates_artifact(
            node_id=node_id,
            node_title=node_title,
            candidates=sorted_candidates,
        )
        candidates_path = f"{YOUTUBE_CANDIDATES_DIR}/{node_id}_candidates.json"
        save_json(candidates_artifact, candidates_path)

        # ------------------------------------------------------------
        # Step 2: Try transcript fetch in descending viewCount order
        # ------------------------------------------------------------
        selected_video = None
        raw_transcript = None
        source_info = "unknown"

        for candidate in sorted_candidates:
            try:
                fetch_res = TranscriptFetcher.fetch(candidate["video_id"])
                raw_transcript = fetch_res["transcript"]
                source_info = fetch_res["source_info"]
                selected_video = candidate
                break
            except Exception as e:
                print(f"Transcript fetch failed for primary candidate {candidate['video_id']}: {e}")

        # ------------------------------------------------------------
        # Layer 3: Dynamic AI-Generated Slide Fallback (Triggered immediately if Layer 1 fails)
        # ------------------------------------------------------------
        if selected_video is None or raw_transcript is None:
            print(f"\n[FALLBACK] No translatable transcripts found on YouTube for {node_id}!")
            print(f"[FALLBACK] Gracefully compiling AI Slides, Narration, and Audio for node {node_id}...")
            
            try:
                # 1. Load generated outline file from Stage 3
                node_file_path = Path(NODES_DIR) / f"{node_id}.json"
                if not node_file_path.exists():
                    raise FileNotFoundError(f"Node outline file not found: {node_file_path}")
                
                with open(node_file_path, "r", encoding="utf-8") as f:
                    node_json = json.load(f)
                
                # 2. Build and export slides
                slide_artifact = SlideExporter.build_slide_artifact(node_json)
                slide_path = f"{SLIDES_DIR}/{node_id}_slides.json"
                SlideExporter.save(slide_artifact, slide_path)
                
                # 3. Build and export narration script
                narration_artifact = NarrationExporter.build_narration_artifact(node_json)
                narration_path = f"{NARRATION_DIR}/{node_id}_narration.json"
                NarrationExporter.save(narration_artifact, narration_path)
                
                # 4. Synthesize TTS audio using Amy
                tts = AmyTTS(model_path=AMY_MODEL_PATH, config_path=None)
                audio_segments = tts.synthesize_segments(
                    node_id=node_id,
                    segments=narration_artifact["segments"],
                    output_dir=AUDIO_DIR,
                )
                
                # 5. Build subtitles
                srt_text = SubtitleBuilder.build_srt(audio_segments)
                subtitle_path = f"{SUBTITLES_DIR}/{node_id}.srt"
                SubtitleBuilder.save_srt(srt_text, subtitle_path)
                
                # 6. Add slide fallback entry into manifest!
                node_entries.append(
                    {
                        "node_id": node_id,
                        "node_title": node_title,
                        "source_type": "slides_fallback",
                        "slides_path": slide_path,
                        "narration_path": narration_path,
                        "audio_segments": audio_segments,
                        "subtitle_path": subtitle_path,
                    }
                )
                
                # 7. Write to generation logs
                generation_logs.append({
                    "node_id": node_id,
                    "node_title": node_title,
                    "timestamp": datetime.datetime.now().isoformat(),
                    "status": "fallback",
                    "generation_method": "slides_fallback",
                    "reason": "No English or translatable captions found across primary or expanded search candidates.",
                    "candidates_attempted_count": len(sorted_candidates) if 'sorted_candidates' in locals() else 0
                })
                
                print(f"[LOG] Successfully compiled AI Slide Fallback for {node_id} - {node_title}")
                continue  # skip the rest of YouTube curation steps for this node!
                
            except Exception as e_fallback:
                raise RuntimeError(
                    f"Failed to generate dynamic slide fallback for {node_id}: {e_fallback}"
                ) from e_fallback

        selected_artifact = VideoSelector.build_selected_video_artifact(
            node_id=node_id,
            node_title=node_title,
            selected_video=selected_video,
        )
        selected_path = f"{SELECTED_VIDEOS_DIR}/{node_id}_selected_video.json"
        save_json(selected_artifact, selected_path)

        # ------------------------------------------------------------
        # Step 3: Normalize transcript
        # ------------------------------------------------------------
        normalized_items = TranscriptNormalizer.normalize(raw_transcript)
        normalized_artifact = TranscriptNormalizer.build_artifact(
            video_id=selected_video["video_id"],
            node_id=node_id,
            node_title=node_title,
            items=normalized_items,
        )
        transcript_path = f"{TRANSCRIPTS_DIR}/{node_id}_normalized_input.json"
        save_json(normalized_artifact, transcript_path)

        # ------------------------------------------------------------
        # Step 4: Build segmentation prompt
        # ------------------------------------------------------------
        messages = TopicRangePromptBuilder.build_messages(
            segments=normalized_items,
        )

        raw_output_path = f"{CHUNK_RANGES_DIR}/{node_id}_model_output_raw.txt"
        topic_ranges_path = f"{CHUNK_RANGES_DIR}/{node_id}_topics_ranges.json"
        validation_path = f"{CHUNK_RANGES_DIR}/{node_id}_validation_report.json"
        patch_path = f"{CHUNK_RANGES_DIR}/{node_id}_patch_report.json"

        topic_ranges = None
        validation_report = None
        patch_report = None
        last_error = None

        # ------------------------------------------------------------
        # Step 5: Generate + parse retry, then validate + patch retry
        # ------------------------------------------------------------
        for attempt in range(TOPIC_RANGE_MAX_RETRIES + 1):
            # --------------------------------------------------------
            # A. Parse-stage retry
            # --------------------------------------------------------
            parse_success = False

            for parse_attempt in range(TOPIC_RANGE_MAX_RETRIES + 1):
                raw_text = ranges_gen.generate_raw_output(messages)
                cleaned_text = ModelOutputCleaner.clean(raw_text)
                save_text(cleaned_text, raw_output_path)

                try:
                    topic_ranges = TopicRangesParser.parse(cleaned_text)
                    parse_success = True
                    break

                except TopicRangesTruncatedOutputError as e:
                    last_error = (
                        f"Truncated output for {node_id} on parse attempt "
                        f"{parse_attempt + 1}: {e}"
                    )
                    print(last_error)

                except TopicRangesParseError as e:
                    last_error = (
                        f"Parse error for {node_id} on parse attempt "
                        f"{parse_attempt + 1}: {e}"
                    )
                    print(last_error)

            if not parse_success:
                raise RuntimeError(
                    f"Failed to parse topic ranges for {node_id} after "
                    f"{TOPIC_RANGE_MAX_RETRIES + 1} parse attempts. "
                    f"Last error: {last_error}"
                )

            assert topic_ranges is not None

            # --------------------------------------------------------
            # B. Validate parsed ranges
            # --------------------------------------------------------
            validation_report = TopicRangesValidator.validate(
                topic_ranges,
                normalized_items,
            )
            save_json(validation_report, validation_path)

            if validation_report["ok"]:
                patch_report = {
                    "patched": False,
                    "patches": [],
                    "topic_ranges": topic_ranges,
                }
                save_json(patch_report, patch_path)
                save_json(topic_ranges, topic_ranges_path)
                break

            last_error = "; ".join(validation_report["errors"])
            print(
                f"Topic range validation failed for {node_id} on attempt "
                f"{attempt + 1}: {last_error}"
            )

            # --------------------------------------------------------
            # C. Deterministic patch
            # --------------------------------------------------------
            patch_report = TopicRangesPatcher.patch(topic_ranges, normalized_items)
            save_json(patch_report, patch_path)

            topic_ranges = patch_report["topic_ranges"]

            validation_report = TopicRangesValidator.validate(
                topic_ranges,
                normalized_items,
            )
            save_json(validation_report, validation_path)

            if validation_report["ok"]:
                save_json(topic_ranges, topic_ranges_path)
                break

            # --------------------------------------------------------
            # D. If still invalid, regenerate on next outer retry
            # --------------------------------------------------------
            last_error = "; ".join(validation_report["errors"])

            if attempt == TOPIC_RANGE_MAX_RETRIES:
                raise TopicRangesValidationError(
                    f"Failed for node {node_id} after "
                    f"{TOPIC_RANGE_MAX_RETRIES + 1} attempts. "
                    f"Last error: {last_error}"
                )

        assert topic_ranges is not None

        # ------------------------------------------------------------
        # Step 6: Derive final topics.json from ranges + transcript
        # ------------------------------------------------------------
        topics = TopicsDeriver.derive(
            video_id=selected_video["video_id"],
            node_id=node_id,
            node_title=node_title,
            topic_ranges=topic_ranges,
            normalized_items=normalized_items,
        )
        topics_path = f"{CHUNKS_DIR}/{node_id}_topics.json"
        save_json(topics, topics_path)

        node_entries.append(
            {
                "node_id": node_id,
                "node_title": node_title,
                "source_type": "youtube",
                "candidates_path": candidates_path,
                "selected_video_path": selected_path,
                "normalized_input_path": transcript_path,
                "model_output_raw_path": raw_output_path,
                "topic_ranges_path": topic_ranges_path,
                "topics_path": topics_path,
            }
        )

        generation_logs.append({
            "node_id": node_id,
            "node_title": node_title,
            "timestamp": datetime.datetime.now().isoformat(),
            "status": "success",
            "generation_method": "youtube",
            "video_details": {
                "video_id": selected_video["video_id"],
                "title": selected_video["title"],
                "channel": selected_video.get("channel_title"),
                "view_count": selected_video.get("view_count"),
                "transcript_language": "English (Native)" if source_info == "native" else "English (Auto-Translated)"
            }
        })

        print(f"Completed YouTube chunking for {node_id}")

    # ------------------------------------------------------------
    # Step 7: Save final YouTube course manifest & Detailed logs
    # ------------------------------------------------------------
    manifest = ChunkCourseBuilder.build_manifest(
        topic=topic,
        selected_branch="youtube",
        node_entries=node_entries,
    )
    ChunkCourseBuilder.save(manifest, YOUTUBE_COURSE_MANIFEST_PATH)
    print("\nYouTube course manifest saved to:")
    print(YOUTUBE_COURSE_MANIFEST_PATH)

    log_path = "data/output/youtube_course/generation_log.json"
    save_json(generation_logs, log_path)
    print(f"Detailed generation log saved to: {log_path}\n")


if __name__ == "__main__":
    main()