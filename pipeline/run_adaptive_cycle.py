"""Stage 7 runner: full end-to-end adaptive cycle."""

from typing import Any, Dict


import json

from adaptive.learner_state_manager import LearnerStateManager
from pipeline.run_branch_selection import main as run_branch_selection
from pipeline.run_generated_branch import main as run_generated_branch
from pipeline.run_initial_assessment import main as run_initial_assessment
from pipeline.run_learning_path_generation import main as run_learning_path_generation
from pipeline.run_node_generation import main as run_node_generation
from pipeline.run_post_assessment import main as run_post_assessment
from pipeline.run_youtube_branch import main as run_youtube_branch

LEARNER_STATE_PATH = "data/intermediate/learner_state/learner_state.json"


def print_stage(title: str) -> None:
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


def print_final_summary() -> None:
    learner_state = LearnerStateManager.load(LEARNER_STATE_PATH)

    summary = {
        "topic": learner_state.get("topic"),
        "initial_score": learner_state.get("initial_score"),
        "post_score": learner_state.get("post_score"),
        "previous_difficulty": learner_state.get("previous_difficulty"),
        "current_difficulty": learner_state.get("current_difficulty"),
        "selected_branch": learner_state.get("selected_branch"),
        "completed_nodes": learner_state.get("completed_nodes", []),
        "branch_history": learner_state.get("branch_history", []),
    }

    print_stage("FINAL ADAPTIVE CYCLE SUMMARY")
    print(json.dumps(summary, indent=2))


def main() -> None:
    print_stage("PHASE 1 — INITIAL ASSESSMENT")
    run_initial_assessment()

    print_stage("PHASE 2 — LEARNING PATH GENERATION")
    run_learning_path_generation()

    print_stage("PHASE 3 — NODE GENERATION")
    run_node_generation()

    print_stage("PHASE 4 — BRANCH SELECTION")
    run_branch_selection()

    learner_state = LearnerStateManager.load(LEARNER_STATE_PATH)
    selected_branch = learner_state.get("selected_branch")

    if selected_branch == "generated":
        print_stage("PHASE 5A — GENERATED CONTENT BRANCH")
        run_generated_branch()

    elif selected_branch == "youtube":
        print_stage("PHASE 5B — YOUTUBE BRANCH")
        run_youtube_branch()

    else:
        raise RuntimeError(
            f"Invalid selected_branch in learner_state.json: {selected_branch}"
        )

    print_stage("PHASE 6 — POST ASSESSMENT + ADAPTIVE UPDATE")
    run_post_assessment()

    print_final_summary()


if __name__ == "__main__":
    main()

