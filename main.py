"""Main entrypoint for the adaptive course engine."""

from pipeline.run_adaptive_cycle import run_adaptive_cycle


def main() -> None:
    """Run the end-to-end adaptive learning cycle."""
    run_adaptive_cycle(topic="ALL of Linear Algebra in 7minutes")


if __name__ == "__main__":
    main()

