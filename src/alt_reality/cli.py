"""CLI helper to preview alternate reality content."""

from __future__ import annotations

import argparse
from typing import Iterable, List

from .generator import AVAILABLE_CATEGORIES, ContentGenerator


def generate_preview(category: str, count: int = 1, seed: int | None = None) -> str:
    """Generate preview text for the requested category."""
    if count <= 0:
        raise ValueError("Count must be greater than zero.")
    generator = ContentGenerator(seed=seed)
    posts: List[str] = [generator.generate(category) for _ in range(count)]
    return "\n\n".join(posts)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Preview witty, casual alternate reality posts without exceeding 280 characters."
        )
    )
    parser.add_argument(
        "-c",
        "--category",
        choices=sorted(set(AVAILABLE_CATEGORIES)),
        default="breaking",
        help="Content category to generate (breaking, update, diary, global).",
    )
    parser.add_argument(
        "-n",
        "--count",
        type=int,
        default=1,
        help="Number of posts to generate for the preview.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Seed the random generator for reproducible previews.",
    )
    return parser


def main(argv: Iterable[str] | None = None) -> None:
    parser = _build_parser()
    args = parser.parse_args(argv)
    preview = generate_preview(args.category, args.count, args.seed)
    print(preview)


if __name__ == "__main__":
    main()
