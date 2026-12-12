"""Measure pipeline speech latency once per turn, using Pipecat's clock."""

from __future__ import annotations

import math
from pathlib import Path

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    ErrorFrame,
    UserStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import BaseObserver, FramePushed

from .transcript import TranscriptLogger, read_transcript


class LatencyObserver(BaseObserver):
    def __init__(self, transcript: TranscriptLogger, callback=None, error_callback=None):
        super().__init__(observe_every_push=False)
        self.transcript = transcript
        self.callback = callback
        self.error_callback = error_callback
        self.stopped_at: int | None = None

    async def on_push_frame(self, data: FramePushed):
        if not data.first_push:
            return
        if isinstance(data.frame, ErrorFrame):
            self.transcript.write("event", "provider_error", fatal=data.frame.fatal)
            recovered = await self.error_callback(data) if self.error_callback else False
            if self.callback and not recovered:
                await self.callback({"type": "error", "text":
                                     "Dịch vụ âm thanh hoặc mô hình gặp lỗi. Hãy thử kết nối lại."})
            return
        if isinstance(data.frame, UserStartedSpeakingFrame):
            self.stopped_at = None
        elif isinstance(data.frame, UserStoppedSpeakingFrame):
            self.stopped_at = data.timestamp
        elif isinstance(data.frame, BotStartedSpeakingFrame) and self.stopped_at is not None:
            seconds = max(0.0, (data.timestamp - self.stopped_at) / 1_000_000_000)
            self.stopped_at = None
            self.transcript.write("metric", "speech_latency", latency_s=round(seconds, 4))
            if self.callback:
                await self.callback({"type": "latency", "seconds": round(seconds, 4)})


def summarize_latency(paths: list[Path]) -> dict:
    values = sorted(
        float(row["latency_s"])
        for path in paths for row in read_transcript(path)
        if row.get("text") == "speech_latency" and "latency_s" in row
        and math.isfinite(float(row["latency_s"])) and float(row["latency_s"]) >= 0
    )
    if not values:
        return {"count": 0, "mean_s": None, "p90_s": None}
    return {"count": len(values), "mean_s": sum(values) / len(values),
            "p90_s": values[math.ceil(len(values) * 0.9) - 1]}
