from __future__ import annotations

import re
from collections import defaultdict
from typing import Callable, Dict, Iterable, List, Mapping

ReplyHook = Callable[[str, Mapping[str, object]], str | None]
BaseGenerator = Callable[[Mapping[str, object]], str]


class ContentEngine:
    def __init__(
        self,
        base_generator: BaseGenerator,
        hooks: Mapping[str, Iterable[ReplyHook] | ReplyHook] | None = None,
    ) -> None:
        self._base_generator = base_generator
        self._hooks: Dict[str, List[ReplyHook]] = defaultdict(list)
        if hooks:
            for user_id, hook_group in hooks.items():
                if callable(hook_group):
                    self.register_hook(user_id, hook_group)
                    continue
                for hook in hook_group:
                    self.register_hook(user_id, hook)

    def register_hook(self, user_id: str, hook: ReplyHook) -> None:
        self._hooks[str(user_id)].append(hook)

    def generate_reply(self, user_id: str, mention: Mapping[str, object]) -> str:
        base_reply = self._ensure_text(self._base_generator(mention))
        reply = base_reply
        for hook in self._hooks.get(str(user_id), []):
            outcome = hook(reply, mention)
            if outcome is None:
                continue
            reply = self._ensure_text(outcome)
        return self._normalize(reply)

    def _normalize(self, text: str) -> str:
        collapsed = re.sub(r"\s+", " ", text.strip())
        return collapsed

    def _ensure_text(self, value: object) -> str:
        if not isinstance(value, str):
            raise TypeError("Reply content must be textual")
        if not value.strip():
            raise ValueError("Reply content cannot be empty")
        return value
