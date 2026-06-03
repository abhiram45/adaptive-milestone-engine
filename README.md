# Adaptive Course Engine Scaffold

This scaffold merges the core ideas from:
- Graph_Generator_with_topic_difficulty
- POC Video Chunking

It is designed around these existing artifact contracts:
- `learning_path.json`
- `node.json`
- `normalized_input.json`
- `model_output_raw.txt`
- `topics_ranges.json`
- `validation_report.json`
- `patch_report.json`
- `topics.json`

## Core flow

1. Topic -> initial quiz
2. Quiz score -> difficulty (0-10)
3. Difficulty -> `learning_path.json`
4. Generate `node.json` for all nodes
5. User selects a branch:
   - Generated branch: slides, narration, TTS, subtitles
   - YouTube branch: video selection, transcript fetch, topic ranges, chunk derivation
6. Post-course quiz from the selected branch
7. Threshold update -> difficulty +1 / -1
8. Regenerate path if needed

## Suggested build order

1. `llm/qwen_client.py`
2. `llm/quiz_generator.py`
3. `llm/quiz_evaluator.py`
4. `adaptive/difficulty_mapper.py`
5. `adaptive/learner_state_manager.py`
6. `llm/learning_path_generator.py`
7. `graph/graph_validator.py`
8. `node_content/node_builder.py`
9. `generated_content/tts_amy.py`
10. `youtube/*`
11. `chunking/*`
12. pipeline runners

See `IMPLEMENTATION_FLOW.md` for the staged plan.
