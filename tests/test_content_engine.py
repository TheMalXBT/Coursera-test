from __future__ import annotations

import pytest

from mention_monitor.content import ContentEngine


def base_generator(mention: dict[str, object]) -> str:
    handle = mention["user"]["handle"]
    return f"@{handle} thanks for checking in!"


def underline_hook(reply: str, mention: dict[str, object]) -> str:
    return f"{reply} — stay curious, {mention['user']['handle']}"


def uppercase_hook(reply: str, _: dict[str, object]) -> str:
    return reply.upper()


@pytest.fixture()
def mention() -> dict[str, object]:
    return {"id": 42, "user": {"handle": "alt_user"}, "text": "hello?"}


def test_applies_user_specific_hook(mention: dict[str, object]) -> None:
    engine = ContentEngine(base_generator, hooks={"user-123": underline_hook})
    reply = engine.generate_reply("user-123", mention)
    assert reply == "@alt_user thanks for checking in! — stay curious, alt_user"


def test_falls_back_to_base_when_no_hook(mention: dict[str, object]) -> None:
    engine = ContentEngine(base_generator)
    reply = engine.generate_reply("user-456", mention)
    assert reply == "@alt_user thanks for checking in!"


def test_normalizes_whitespace_after_hooks(mention: dict[str, object]) -> None:
    noisy_hook = lambda reply, _: f"  {reply}\n\n#AltTime  "
    engine = ContentEngine(base_generator, hooks={"user-1": [uppercase_hook, noisy_hook]})
    reply = engine.generate_reply("user-1", mention)
    assert reply == "@ALT_USER THANKS FOR CHECKING IN! #AltTime"


def test_rejects_non_textual_replies(mention: dict[str, object]) -> None:
    def bad_base(_: dict[str, object]) -> str:
        return "  "

    engine = ContentEngine(bad_base)
    with pytest.raises(ValueError):
        engine.generate_reply("user", mention)

    def non_text(_: dict[str, object]):
        return 123  # type: ignore[return-value]

    engine = ContentEngine(non_text)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        engine.generate_reply("user", mention)
