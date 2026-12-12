"""Neural speech cache must not mix answers, voices, or partially failed audio."""

from __future__ import annotations

import edge_tts

from voice_agent import speech


async def test_cache_reuses_only_same_text_voice_and_speed(monkeypatch, tmp_path):
    calls = []

    class Communicate:
        def __init__(self, text, voice, rate):
            calls.append((text, voice, rate))

        async def stream(self):
            yield {"type": "audio", "data": b"complete-audio"}

    monkeypatch.setattr(speech, "SPEECH_CACHE", tmp_path)
    monkeypatch.setattr(speech.edge_tts, "Communicate", Communicate)
    assert await speech.synthesize("Câu một.", "voice-a", 1.0) == b"complete-audio"
    await speech.synthesize("  Câu một.  ", "voice-a", 1.0)
    assert len(calls) == 1
    await speech.synthesize("Câu hai.", "voice-a", 1.0)
    await speech.synthesize("Câu một.", "voice-b", 1.0)
    await speech.synthesize("Câu một.", "voice-a", .97)
    assert len(calls) == 4


async def test_failed_partial_audio_is_not_cached(monkeypatch, tmp_path):
    attempts = []

    class Communicate:
        def __init__(self, *args, **kwargs):
            attempts.append(True)

        async def stream(self):
            if len(attempts) == 1:
                yield {"type": "audio", "data": b"broken-partial"}
                raise edge_tts.exceptions.NoAudioReceived("interrupted")
            yield {"type": "audio", "data": b"good-audio"}

    async def no_delay(seconds):
        return None

    monkeypatch.setattr(speech, "SPEECH_CACHE", tmp_path)
    monkeypatch.setattr(speech.edge_tts, "Communicate", Communicate)
    monkeypatch.setattr(speech.asyncio, "sleep", no_delay)
    assert await speech.synthesize("Xin chào.", "voice-a") == b"good-audio"
    assert len(attempts) == 2
    assert [path.read_bytes() for path in tmp_path.glob("*.mp3")] == [b"good-audio"]
