# Implementation Flow

## Stage 0 - Shared contracts

Lock these schemas before broad coding:
- `learning_path.json`
- `node.json`
- `normalized_input.json`
- `topics_ranges.json`
- `topics.json`
- `learner_state.json`

This prevents downstream breakage across graph generation, node generation, chunking, and UI rendering.

## Stage 1 - Assessment and difficulty

### Goal
Convert learner performance into a stable difficulty level between 0 and 10.

### Modules
- `llm/quiz_generator.py`
- `llm/quiz_evaluator.py`
- `adaptive/difficulty_mapper.py`
- `adaptive/learner_state_manager.py`

### Output artifacts
- `initial_quiz.json`
- `quiz_submission.json`
- `quiz_score.json`
- `learner_state.json`

## Stage 2 - Learning path generation

### Goal
Generate a prerequisite-aware learning path from topic + difficulty.

### Modules
- `llm/learning_path_generator.py`
- `graph/graph_validator.py`
- `graph/graph_repair.py`
- `graph/graph_visualizer.py`

### Output artifacts
- `learning_path.json`
- graph render assets

## Stage 3 - Per-node content generation

### Goal
Generate rich educational content for every node in the learning path.

### Modules
- `node_content/node_builder.py`
- `node_content/node_validator.py`
- `node_content/node_repair.py`

### Output artifacts
- `nodes/<node_id>.json`

## Stage 4 - Branch selection

### Goal
Let the learner choose which delivery branch to use.

### Branches
- Generated branch
- YouTube branch

### Output artifact
- updated `learner_state.json`

## Stage 5A - Generated branch

### Goal
Convert `node.json` into internally generated learning assets.

### Modules
- `generated_content/slide_exporter.py`
- `generated_content/narration_exporter.py`
- `generated_content/tts_amy.py`
- `generated_content/subtitle_builder.py`
- `generated_content/generated_course_builder.py`

### Output artifacts
- slides
- narration JSON / text
- audio WAV files
- subtitles (`.srt` / `.vtt`)
- generated course manifest

## Stage 5B - YouTube branch

### Goal
Select one transcript-accessible YouTube video per node and chunk it semantically.

### Modules
- `youtube/youtube_search.py`
- `youtube/youtube_metadata.py`
- `youtube/video_selector.py`
- `youtube/transcript_fetcher.py`
- `youtube/transcript_normalizer.py`
- `llm/topic_ranges_generator.py`
- `chunking/model_output_cleaner.py`
- `chunking/topic_ranges_parser.py`
- `chunking/topic_ranges_validator.py`
- `chunking/topic_ranges_patcher.py`
- `chunking/topics_deriver.py`
- `chunking/chunk_course_builder.py`

### Output artifacts
- `youtube_candidates.json`
- `selected_video.json`
- `normalized_input.json`
- `model_output_raw.txt`
- `topics_ranges.json`
- `validation_report.json`
- `patch_report.json`
- `topics.json`
- chunked course manifest

## Stage 6 - Post-course reassessment

### Goal
Adapt difficulty based on branch-specific learning completion.

### Modules
- `adaptive/post_assessment.py`
- `adaptive/threshold_updater.py`

### Output artifacts
- `post_quiz.json`
- `post_quiz_score.json`
- `adaptive_update.json`
- updated `learner_state.json`

## Stage 7 - End-to-end orchestration

### Goal
Run the full lifecycle through a single entrypoint.

### Modules
- `pipeline/run_initial_assessment.py`
- `pipeline/run_learning_path_generation.py`
- `pipeline/run_node_generation.py`
- `pipeline/run_generated_branch.py`
- `pipeline/run_youtube_branch.py`
- `pipeline/run_post_assessment.py`
- `pipeline/run_adaptive_cycle.py`

## Key implementation rules

1. Keep the LLM output as small as possible.
2. Derive enriched artifacts in code, not in prompts, when feasible.
3. Keep validator + repair loops around all important JSON outputs.
4. Generate `node.json` for all nodes.
5. In the YouTube branch, choose one selected video per node by descending `viewCount`, with transcript-availability fallback.
6. Base post-course quizzes on the user-selected branch.
