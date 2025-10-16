"""Content generation engine for alternate reality posts."""

from __future__ import annotations

import random
from typing import Dict, Sequence

MAX_LENGTH = 280

TONE_MARKERS: Sequence[str] = ("lol", "tbh", "btw", "kinda", "ngl")

BREAKING_TEMPLATES: Sequence[str] = (
    "{tone}, breaking-ish: {event}. {reaction} {signoff}",
    "{tone}, timeline update: {event}. {reaction} {signoff}",
    "{tone}, cosmic newsflash: {event}. {reaction} {signoff}",
)

BREAKING_EVENTS: Sequence[str] = (
    "the moon just filed a time-off request for next Tuesday",
    "our toaster achieved sentience and wants a podcast deal",
    "traffic lights started syncing with the city's heartbeat",
    "gravity called in sick, so everyone is gently bobbing",
    "a flock of drones formed a jazz band over downtown",
    "the mayor outlawed boring updates for the weekend",
)

BREAKING_REACTIONS: Sequence[str] = (
    "No biggie, we already scheduled a vibe check.",
    "We're 62% sure this is fine.",
    "Stay chill, the interns are on it with cold brew.",
    "Just another Wednesday in this timeline, honestly.",
    "File under: reasons we can't have normal mornings.",
)

DIARY_TEMPLATES: Sequence[str] = (
    "{tone}, dear cosmic diary: {activity}. {feeling} {signoff}",
    "{tone}, scribbling this down: {activity}. {feeling} {signoff}",
    "{tone}, note to tomorrow-me: {activity}. {feeling} {signoff}",
)

DIARY_ACTIVITIES: Sequence[str] = (
    "accidentally time-traveled three minutes ahead to skip small talk",
    "shared brunch with a parallel version of my best friend",
    "taught the houseplants to gossip in Morse code",
    "found glitter in the weather forecast and wore sunglasses indoors",
    "let my coffee manifest an extra Monday",
)

DIARY_FEELINGS: Sequence[str] = (
    "Honestly, it felt like the universe winked first.",
    "Pretty chill, considering the confetti physics involved.",
    "Kinda proud of the chaos-to-cuteness ratio.",
    "Low-key inspiring, high-key sparkling.",
    "Calling it character development with jazz hands.",
)

GLOBAL_TEMPLATES: Sequence[str] = (
    "{tone}, global vibe check: {event} while {scenario}. {reaction} {signoff}",
    "{tone}, planet-wide update: {event} as {scenario}. {reaction} {signoff}",
)

GLOBAL_EVENTS: Sequence[str] = (
    "all maps decided north was negotiable",
    "rainclouds are dropping inspirational quotes instead of drizzle",
    "time zones agreed to take turns being fashionably late",
    "continental drift is speed-running like it found caffeine",
    "volcanoes are now livestreaming their own commentary",
)

GLOBAL_SCENARIOS: Sequence[str] = (
    "the oceans practice synchronized bioluminescence",
    "commuters ride aurora borealis waves to work",
    "everyone barters in playlists and memes",
    "cities swap skylines just to keep things fresh",
    "meteorologists DJ their forecasts with lo-fi beats",
)

GLOBAL_REACTIONS: Sequence[str] = (
    "Probably fine as long as we keep the playlists looping.",
    "We're calling it radical normalcy.",
    "Honestly, just roll with the remix.",
    "Seems legit for a Thursday that won't sit still.",
    "Marking it as mildly epic on the spreadsheet.",
)

SIGNOFFS: Sequence[str] = (
    "Stay weird.",
    "Catch you on the flip timeline.",
    "More soon, if reality cooperates.",
    "Consider this your casual heads-up.",
    "Keep the cosmic receipts handy.",
)

AVAILABLE_CATEGORIES: Sequence[str] = ("breaking", "update", "diary", "global")

_CATEGORY_ALIASES: Dict[str, str] = {
    "breaking": "breaking",
    "update": "breaking",
    "diary": "diary",
    "journal": "diary",
    "global": "global",
    "world": "global",
}


class ContentGenerator:
    """Generate alternate reality content that stays within micro-post limits."""

    def __init__(self, seed: int | None = None) -> None:
        self._random = random.Random(seed)

    def generate(self, category: str) -> str:
        """Generate a post for the requested category."""
        canonical = self._normalize_category(category)
        builder = {
            "breaking": self._build_breaking,
            "diary": self._build_diary,
            "global": self._build_global,
        }[canonical]
        content = builder()
        return self._enforce_limit(content)

    def _normalize_category(self, category: str) -> str:
        key = category.strip().lower()
        if key not in _CATEGORY_ALIASES:
            valid = ", ".join(sorted(set(_CATEGORY_ALIASES.values())))
            raise ValueError(f"Unknown category '{category}'. Try one of: {valid}.")
        return _CATEGORY_ALIASES[key]

    def _choice(self, options: Sequence[str]) -> str:
        return self._random.choice(tuple(options))

    def _build_breaking(self) -> str:
        template = self._choice(BREAKING_TEMPLATES)
        return template.format(
            tone=self._choice(TONE_MARKERS),
            event=self._choice(BREAKING_EVENTS),
            reaction=self._choice(BREAKING_REACTIONS),
            signoff=self._choice(SIGNOFFS),
        )

    def _build_diary(self) -> str:
        template = self._choice(DIARY_TEMPLATES)
        return template.format(
            tone=self._choice(TONE_MARKERS),
            activity=self._choice(DIARY_ACTIVITIES),
            feeling=self._choice(DIARY_FEELINGS),
            signoff=self._choice(SIGNOFFS),
        )

    def _build_global(self) -> str:
        template = self._choice(GLOBAL_TEMPLATES)
        return template.format(
            tone=self._choice(TONE_MARKERS),
            event=self._choice(GLOBAL_EVENTS),
            scenario=self._choice(GLOBAL_SCENARIOS),
            reaction=self._choice(GLOBAL_REACTIONS),
            signoff=self._choice(SIGNOFFS),
        )

    def _enforce_limit(self, text: str) -> str:
        trimmed = text.strip()
        if len(trimmed) <= MAX_LENGTH:
            return trimmed
        clipped = trimmed[: MAX_LENGTH - 1].rstrip()
        return f"{clipped}…"
