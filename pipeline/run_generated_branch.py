"""Stage 5A runner: generated-content branch."""

import json
from pathlib import Path

from adaptive.learner_state_manager import LearnerStateManager
from config.settings import (
    AMY_MODEL_PATH,
    AUDIO_DIR,
    GENERATED_COURSE_MANIFEST_PATH,
    NARRATION_DIR,
    NODES_DIR,
    SLIDES_DIR,
    SUBTITLES_DIR,
)
from generated_content.generated_course_builder import GeneratedCourseBuilder
from generated_content.narration_exporter import NarrationExporter
from generated_content.slide_exporter import SlideExporter
from generated_content.subtitle_builder import SubtitleBuilder
from generated_content.tts_amy import AmyTTS

LEARNER_STATE_PATH = "data/intermediate/learner_state/learner_state.json"


def load_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main() -> None:
    learner_state = LearnerStateManager.load(LEARNER_STATE_PATH)

    selected_branch = learner_state.get("selected_branch")
    if selected_branch != "generated":
        raise RuntimeError(
            f"Selected branch is '{selected_branch}', not 'generated'. "
            f"Run branch selection first or switch branch."
        )

    topic = learner_state["topic"]

    node_files = sorted(Path(NODES_DIR).glob("*.json"))
    if not node_files:
        raise RuntimeError(f"No node files found in {NODES_DIR}")

    # tts = AmyTTS(
    #     model_path=AMY_MODEL_PATH,
    #     config_path=AMY_MODEL_CONFIG_PATH,
    # )
    
    tts = AmyTTS(
    model_path=AMY_MODEL_PATH,
    config_path=None,
    )
    print("Loaded Amy TTS successfully.")
    print("Model path:", AMY_MODEL_PATH)
    # print("Config path:", AMY_MODEL_CONFIG_PATH)

    node_entries = []

    for node_file in node_files:
        node_json = load_json(str(node_file))
        node_id = node_json["node_id"]

        slide_artifact = SlideExporter.build_slide_artifact(node_json)
        slide_path = f"{SLIDES_DIR}/{node_id}_slides.json"
        SlideExporter.save(slide_artifact, slide_path)

        narration_artifact = NarrationExporter.build_narration_artifact(node_json)
        narration_path = f"{NARRATION_DIR}/{node_id}_narration.json"
        NarrationExporter.save(narration_artifact, narration_path)

        audio_segments = tts.synthesize_segments(
            node_id=node_id,
            segments=narration_artifact["segments"],
            output_dir=AUDIO_DIR,
        )

        srt_text = SubtitleBuilder.build_srt(audio_segments)
        subtitle_path = f"{SUBTITLES_DIR}/{node_id}.srt"
        SubtitleBuilder.save_srt(srt_text, subtitle_path)

        node_entries.append(
            {
                "node_id": node_id,
                "title": node_json["title"],
                "slides_path": slide_path,
                "narration_path": narration_path,
                "audio_segments": audio_segments,
                "subtitle_path": subtitle_path,
            }
        )

        print(f"Processed generated assets for {node_id} - {node_json['title']}")

    manifest = GeneratedCourseBuilder.build_manifest(
        topic=topic,
        selected_branch=selected_branch,
        node_entries=node_entries,
    )
    GeneratedCourseBuilder.save(manifest, GENERATED_COURSE_MANIFEST_PATH)

    print("\nGenerated course manifest saved to:")
    print(GENERATED_COURSE_MANIFEST_PATH)


if __name__ == "__main__":
    main()

