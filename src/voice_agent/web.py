"""Browser PCM transport for Docker, without UDP/NAT or client-side API keys."""

from __future__ import annotations

import base64
import json
from contextlib import suppress
from dataclasses import replace
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException, WebSocket
from fastapi.responses import FileResponse
from pipecat.frames.frames import InputAudioRawFrame, InterruptionFrame, OutputAudioRawFrame
from pipecat.runner.types import RunnerArguments
from pipecat.serializers.base_serializer import FrameSerializer
from pipecat.transports.websocket.fastapi import FastAPIWebsocketParams, FastAPIWebsocketTransport
from starlette.websockets import WebSocketDisconnect, WebSocketState

from .bot import run_bot
from .config import PROJECT_ROOT, load_config

PROFILES = {
    "custom": {},
    "baseline": {"vad_stop_secs": 0.2, "llm_max_tokens": 300, "tts_speed": 1.0,
                 "llm_timeout_secs": 15.0},
    "balanced": {"vad_stop_secs": 0.6, "llm_max_tokens": 180, "tts_speed": 1.0,
                 "llm_timeout_secs": 15.0},
    "patient": {"vad_stop_secs": 1.0, "llm_max_tokens": 120, "tts_speed": 1.15,
                "llm_timeout_secs": 15.0},
    "bounded": {"vad_stop_secs": 0.6, "llm_max_tokens": 180, "tts_speed": 1.0,
                "llm_timeout_secs": 6.0},
}


class BrowserSerializer(FrameSerializer):
    async def deserialize(self, data):
        if isinstance(data, bytes) and len(data) % 2 == 0 and len(data) <= 64000:
            return InputAudioRawFrame(data, 16000, 1)
        return None

    async def serialize(self, frame):
        if isinstance(frame, OutputAudioRawFrame):
            return json.dumps({"type": "audio", "rate": frame.sample_rate,
                               "audio": base64.b64encode(frame.audio).decode()})
        if isinstance(frame, InterruptionFrame):
            return json.dumps({"type": "interrupt"})
        return None


def create_app() -> FastAPI:
    app = FastAPI(title="Git Bạn Đồng Hành")

    @app.get("/client")
    @app.get("/")
    async def client():
        return FileResponse(PROJECT_ROOT / "src/voice_agent/client.html")

    @app.get("/health")
    async def health():
        cfg = load_config()
        cfg.validate()
        return {"status": "ok", "agent": cfg.agent_name, "profiles": list(PROFILES)}

    @app.get("/fixtures/{number}")
    async def fixture(number: int):
        path = PROJECT_ROOT / "logs/fixtures" / f"{number:02d}.wav"
        if not 1 <= number <= 25 or not path.is_file():
            raise HTTPException(404, "Chưa tạo âm thanh mẫu")
        return FileResponse(path, media_type="audio/wav")

    @app.websocket("/ws")
    async def session(ws: WebSocket, profile: str = "custom"):
        if profile not in PROFILES:
            await ws.close(code=1008)
            return
        origin = ws.headers.get("origin", "")
        # Local app only. Test clients without an Origin can use this endpoint too.
        if origin and (urlsplit(origin).scheme not in {"http", "https"}
                       or urlsplit(origin).netloc != ws.headers.get("host")):
            await ws.close(code=1008)
            return
        cfg = replace(load_config(), **PROFILES[profile])
        cfg.validate()
        await ws.accept()
        transport = FastAPIWebsocketTransport(
            websocket=ws,
            params=FastAPIWebsocketParams(
                audio_in_enabled=True, audio_out_enabled=True,
                audio_in_sample_rate=16000, audio_out_sample_rate=24000,
                serializer=BrowserSerializer(),
            ),
        )
        async def emit(event):
            if ws.application_state == WebSocketState.CONNECTED:
                with suppress(WebSocketDisconnect, RuntimeError):
                    await ws.send_json(event)

        runner_args = RunnerArguments()
        runner_args.handle_sigint = False
        await run_bot(transport, runner_args, cfg,
                      event_callback=emit, websocket_mode=True)

    return app


def serve(host: str, port: int):
    import uvicorn

    uvicorn.run(create_app(), host=host, port=port)
