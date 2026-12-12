"""Vietnamese Edge speech adapter. Audio is decoded in memory; never logged."""

from __future__ import annotations

import asyncio
import hashlib
import io
import json
import tempfile
import wave
from pathlib import Path

import av
import edge_tts
from pipecat.frames.frames import ErrorFrame, TTSAudioRawFrame
from pipecat.services.settings import TTSSettings
from pipecat.services.tts_service import TextAggregationMode, TTSService
from pipecat.transcriptions.language import Language

from .config import PROJECT_ROOT

SPEECH_CACHE = PROJECT_ROOT / "logs" / "tts-cache"


async def synthesize(text: str, voice: str, speed: float = 1.0) -> bytes:
    text = " ".join(text.split())
    payload = json.dumps([voice, speed, text], ensure_ascii=False).encode()
    digest = hashlib.sha256(payload).hexdigest()
    target = SPEECH_CACHE / f"{digest}.mp3"
    if target.is_file() and target.stat().st_size:
        return target.read_bytes()
    rate = f"{round((speed - 1) * 100):+d}%"
    for attempt in range(3):
        chunks = []
        try:
            async for chunk in edge_tts.Communicate(text, voice, rate=rate).stream():
                if chunk["type"] == "audio":
                    chunks.append(chunk["data"])
            encoded = b"".join(chunks)
            if not encoded:
                raise edge_tts.exceptions.NoAudioReceived("Empty synthesis")
            SPEECH_CACHE.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=SPEECH_CACHE, suffix=".part", delete=False) as out:
                out.write(encoded)
                temporary = Path(out.name)
            temporary.replace(target)
            return encoded
        except (edge_tts.exceptions.NoAudioReceived,
                edge_tts.exceptions.ConnectionClosedBeforeAudio):
            if attempt == 2:
                raise
            await asyncio.sleep(1 + attempt)
    raise RuntimeError("No speech audio")


def decode_pcm(encoded: bytes, sample_rate: int = 24000) -> bytes:
    resampler = av.AudioResampler(format="s16", layout="mono", rate=sample_rate)
    chunks = []
    with av.open(io.BytesIO(encoded)) as container:
        for frame in container.decode(audio=0):
            chunks.extend(f.to_ndarray().tobytes() for f in resampler.resample(frame))
        chunks.extend(f.to_ndarray().tobytes() for f in resampler.resample(None))
    return b"".join(chunks)


class EdgeTTSService(TTSService):
    Settings = TTSSettings

    def __init__(self, voice: str, speed: float = 1.0):
        super().__init__(
            sample_rate=24000, push_start_frame=True, push_stop_frames=True,
            # GroundingGuard already supplies a complete answer in one text frame.
            # Synthesize it together to preserve paragraph-level intonation.
            text_aggregation_mode=TextAggregationMode.TOKEN,
            settings=self.Settings(model="edge-neural", voice=voice, language=Language.VI),
        )
        self.voice = voice
        self.speed = speed

    def can_generate_metrics(self) -> bool:
        return True

    async def run_tts(self, text: str, context_id: str):
        await self.start_ttfb_metrics()
        try:
            encoded = await synthesize(text, self.voice, self.speed)
            pcm = decode_pcm(encoded)
            await self.stop_ttfb_metrics()
            # 20 ms mono PCM chunks, paced by the output transport.
            for offset in range(0, len(pcm), 960):
                yield TTSAudioRawFrame(pcm[offset:offset + 960], 24000, 1,
                                       context_id=context_id)
        except Exception as exc:
            yield ErrorFrame(f"TTS unavailable ({type(exc).__name__})")


class EspeakTTSService(TTSService):
    """Offline CPU speech. Predictable latency; more robotic than neural voices."""

    def __init__(self, voice: str, speed: float = 1.0):
        super().__init__(
            sample_rate=24000, push_start_frame=True, push_stop_frames=True,
            settings=TTSSettings(model="espeak-ng", voice=voice, language=Language.VI),
        )
        self.voice = voice
        self.speed = speed

    def can_generate_metrics(self) -> bool:
        return True

    async def run_tts(self, text: str, context_id: str):
        await self.start_ttfb_metrics()
        try:
            process = await asyncio.create_subprocess_exec(
                "espeak-ng", "-v", self.voice, "-s", str(round(175 * self.speed)),
                "--stdout", "--stdin", stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
            )
            try:
                encoded, _ = await asyncio.wait_for(process.communicate(text.encode()), timeout=15)
            finally:
                if process.returncode is None:
                    process.kill()
                    await process.wait()
            if process.returncode:
                raise RuntimeError("speech process failed")
            with wave.open(io.BytesIO(encoded), "rb") as wav:
                pcm, rate = wav.readframes(wav.getnframes()), wav.getframerate()
            await self.stop_ttfb_metrics()
            for offset in range(0, len(pcm), 882):
                yield TTSAudioRawFrame(pcm[offset:offset + 882], rate, 1,
                                       context_id=context_id)
        except Exception as exc:
            yield ErrorFrame(f"TTS unavailable ({type(exc).__name__})")
