"""Enforce source-only spoken answers instead of relying on a model's promise."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pipecat.frames.frames import (
    InterruptionFrame,
    LLMFullResponseEndFrame,
    LLMFullResponseStartFrame,
    LLMTextFrame,
)
from pipecat.processors.frame_processor import FrameProcessor

from .knowledge import normalize
from .tools import SEARCH_KNOWLEDGE, fallback_answer, search_knowledge

SMALL_TALK = {"xin chao", "chao", "chao ban", "cam on", "cam on ban", "tam biet", "hello", "hi"}


@dataclass
class GroundingState:
    query: str = ""
    result: dict[str, Any] | None = None
    mode: str = "greeting"
    required: bool = True
    failed: bool = False

    def reset(self, query: str):
        self.query, self.result, self.mode, self.failed = query, None, "llm", False
        self.required = normalize(query) not in SMALL_TALK


class GroundingGuard(FrameProcessor):
    """Buffer one model response. For knowledge, emit only a retrieved source answer.

    Tool-call control frames pass through unchanged. Source evidence lasts only for
    the current user turn; interruption drops buffered model prose.
    """

    def __init__(self, kb, cfg, state: GroundingState, transcript):
        super().__init__()
        self.kb, self.cfg, self.state, self.transcript = kb, cfg, state, transcript
        self.parts: list[str] = []

    async def process_frame(self, frame, direction):
        await super().process_frame(frame, direction)
        if isinstance(frame, (LLMFullResponseStartFrame, InterruptionFrame)):
            self.parts.clear()
        if isinstance(frame, LLMTextFrame):
            self.parts.append(frame.text)
            return
        if isinstance(frame, LLMFullResponseEndFrame) and self.parts:
            text = "".join(self.parts)
            self.parts.clear()
            if not self.state.failed:
                if self.state.required:
                    if self.state.result is None:
                        self.state.result = search_knowledge(self.kb, self.cfg, self.state.query)
                        self.transcript.write("tool", self.state.query, name=SEARCH_KNOWLEDGE,
                                              mode="guard_lookup", result=self.state.result)
                    text = fallback_answer(self.state.result, self.cfg.language)
                    self.state.mode = "kb_grounded"
                await self.push_frame(LLMTextFrame(text), direction)
        await self.push_frame(frame, direction)
