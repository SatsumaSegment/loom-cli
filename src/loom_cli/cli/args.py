import argparse
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Start the coding agent.")
    parser.add_argument(
        "-w",
        "--workspace",
        help="The path to the root folder you want to open the coding agent in.",
        type=Path,
        default=Path("."),
    )
    return parser.parse_args()