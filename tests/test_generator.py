from __future__ import annotations

import pytest

from alt_reality import ContentGenerator, TONE_MARKERS
from alt_reality.cli import generate_preview
from alt_reality.generator import AVAILABLE_CATEGORIES


@pytest.mark.parametrize("category", AVAILABLE_CATEGORIES)
def test_generated_content_is_within_micro_limit(category: str) -> None:
    generator = ContentGenerator(seed=42)
    for _ in range(25):
        post = generator.generate(category)
        assert len(post) <= 280


@pytest.mark.parametrize("category", AVAILABLE_CATEGORIES)
def test_generated_content_has_witty_casual_tone(category: str) -> None:
    generator = ContentGenerator(seed=99)
    post = generator.generate(category)
    tone_present = any(marker in post.lower() for marker in TONE_MARKERS)
    assert tone_present, f"Tone markers missing from post: {post}"


def test_invalid_category_raises_value_error() -> None:
    generator = ContentGenerator()
    with pytest.raises(ValueError):
        generator.generate("newsflash")


def test_cli_preview_respects_count_and_limit() -> None:
    preview = generate_preview("diary", count=2, seed=7)
    posts = preview.split("\n\n")
    assert len(posts) == 2
    for post in posts:
        assert len(post) <= 280


def test_cli_preview_rejects_non_positive_count() -> None:
    with pytest.raises(ValueError):
        generate_preview("global", count=0)


def test_cli_preview_is_deterministic_with_seed() -> None:
    preview_one = generate_preview("breaking", count=1, seed=123)
    preview_two = generate_preview("breaking", count=1, seed=123)
    assert preview_one == preview_two
