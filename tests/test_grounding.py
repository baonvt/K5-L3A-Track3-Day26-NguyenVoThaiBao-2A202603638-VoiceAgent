"""Regression: ungrounded model prose and previous-turn evidence must never be spoken."""

from __future__ import annotations

from pipecat.frames.frames import LLMFullResponseEndFrame, LLMTextFrame
from pipecat.processors.frame_processor import FrameDirection

from voice_agent.config import load_config
from voice_agent.grounding import GroundingGuard, GroundingState
from voice_agent.knowledge import KnowledgeBase
from voice_agent.transcript import TranscriptLogger, read_transcript


async def test_guard_replaces_unsupported_command_and_expires_previous_evidence(base_env, tmp_path):
    cfg = load_config(base_env)
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    state = GroundingState()
    state.reset("bỏ stage")
    source = "Chạy git restore --staged để bỏ stage và giữ nội dung tệp."
    state.result = {"found": True, "results": [{"answer": source + "\nNguồn: example"}]}
    transcript = TranscriptLogger("guard", tmp_path)
    guard = GroundingGuard(kb, cfg, state, transcript)
    frames = []

    async def capture(frame, direction):
        frames.append(frame)

    guard.push_frame = capture
    await guard.process_frame(LLMTextFrame("Dùng git stash drop."), FrameDirection.DOWNSTREAM)
    assert not frames  # no partial unsupported command may reach TTS
    await guard.process_frame(LLMFullResponseEndFrame(), FrameDirection.DOWNSTREAM)
    assert [f.text for f in frames if isinstance(f, LLMTextFrame)] == [source]
    state.reset("giá vàng hôm nay")
    assert state.result is None
    frames.clear()
    await guard.process_frame(LLMTextFrame("Giá vàng tăng."), FrameDirection.DOWNSTREAM)
    await guard.process_frame(LLMFullResponseEndFrame(), FrameDirection.DOWNSTREAM)
    spoken = [f.text for f in frames if isinstance(f, LLMTextFrame)]
    assert spoken == ["Xin lỗi, mình chưa có thông tin này trong tài liệu."]
    assert read_transcript(transcript.path)[0]["mode"] == "guard_lookup"


async def test_failed_completion_does_not_release_partial_prose(base_env, tmp_path):
    cfg = load_config(base_env)
    state = GroundingState()
    state.reset("câu hỏi")
    guard = GroundingGuard(KnowledgeBase.from_file(cfg.knowledge_path), cfg, state,
                           TranscriptLogger("partial", tmp_path))
    frames = []

    async def capture(frame, direction):
        frames.append(frame)

    guard.push_frame = capture
    await guard.process_frame(LLMTextFrame("Chưa kiểm chứng"), FrameDirection.DOWNSTREAM)
    state.failed = True
    await guard.process_frame(LLMFullResponseEndFrame(), FrameDirection.DOWNSTREAM)
    assert not any(isinstance(frame, LLMTextFrame) for frame in frames)
