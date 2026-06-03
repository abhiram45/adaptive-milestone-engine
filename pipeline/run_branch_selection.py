import json

from adaptive.branch_selector import BranchSelector
from adaptive.learner_state_manager import LearnerStateManager

LEARNER_STATE_PATH = "data/intermediate/learner_state/learner_state.json"


def main() -> None:
    learner_state = LearnerStateManager.load(LEARNER_STATE_PATH)

    print("\nCurrent learner state:")
    print(json.dumps(learner_state, indent=2))

    selected_branch = BranchSelector.choose_branch_interactive()

    learner_state = LearnerStateManager.update_selected_branch(
        learner_state,
        selected_branch,
    )
    LearnerStateManager.save(learner_state, LEARNER_STATE_PATH)

    print("\nUpdated learner state:")
    print(json.dumps(learner_state, indent=2))
    print(f"\nSaved to: {LEARNER_STATE_PATH}")


if __name__ == "__main__":
    main()