"""Branch selection helpers."""

from typing import List

from config.settings import AVAILABLE_BRANCHES


class BranchSelector:
    @staticmethod
    def validate_branch(branch: str) -> str:
        branch = branch.strip().lower()
        if branch not in AVAILABLE_BRANCHES:
            raise ValueError(
                f"Invalid branch '{branch}'. Allowed branches: {AVAILABLE_BRANCHES}"
            )
        return branch

    @staticmethod
    def choose_branch_interactive() -> str:
        print("\n=== Branch Selection ===")
        print("Choose a learning branch:")
        for idx, branch in enumerate(AVAILABLE_BRANCHES, start=1):
            print(f"  {idx}. {branch}")

        while True:
            raw = input("Enter branch name or number: ").strip()

            if raw.isdigit():
                idx = int(raw)
                if 1 <= idx <= len(AVAILABLE_BRANCHES):
                    return AVAILABLE_BRANCHES[idx - 1]

            try:
                return BranchSelector.validate_branch(raw)
            except ValueError as e:
                print(str(e))

