"""Send real PCM through the browser's Pipecat transport and retain measured evidence.

Input is disclosed synthetic Vietnamese speech, not a human microphone recording.
No fabricated STT, responses, timings, or success judgements are produced.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import time
import wave
from pathlib import Path

import websockets


async def run(args):
    root = Path(__file__).resolve().parents[1]
    questions = json.loads((root / "eval/questions.json").read_text(encoding="utf-8"))
    manifest_path = root / "logs/fixtures/manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) \
        if manifest_path.exists() else {}
    results = []
    async with websockets.connect(f"{args.url}/ws?profile={args.profile}",
                                  max_size=4_000_000) as ws:
        pending = bytearray()
        events = asyncio.Queue()
        finished_at = None
        first_audio_at = None
        audio_chunks = []

        async def sender():
            nonlocal finished_at
            had_speech = False
            while True:
                if pending:
                    chunk = bytes(pending[:640])
                    del pending[:640]
                    chunk += b"\0" * (640 - len(chunk))
                    had_speech = True
                else:
                    if had_speech:
                        finished_at = time.monotonic()
                        had_speech = False
                    chunk = b"\0" * 640
                await ws.send(chunk)
                await asyncio.sleep(0.02)

        async def receiver():
            nonlocal first_audio_at
            try:
                async for raw in ws:
                    event = json.loads(raw)
                    if event["type"] == "audio":
                        if finished_at is not None and first_audio_at is None:
                            first_audio_at = time.monotonic()
                        audio_chunks.append(base64.b64decode(event["audio"]))
                    else:
                        await events.put(event)
            finally:
                await events.put({"type": "closed"})

        tasks = [asyncio.create_task(sender()), asyncio.create_task(receiver())]
        try:
            session_id = "unknown"
            # Consume the actual spoken greeting before asking any test question.
            async with asyncio.timeout(60):
                while True:
                    event = await events.get()
                    print("greeting", event, flush=True)
                    if event["type"] == "session":
                        session_id = event["id"]
                    if event["type"] == "assistant" and event.get("text", "").strip():
                        break
                    if event["type"] == "error":
                        raise RuntimeError(event["text"])
                    if event["type"] == "closed":
                        raise RuntimeError("WebSocket closed before greeting")
            for number in args.numbers:
                case = questions[number - 1]
                with wave.open(str(root / "logs/fixtures" / f"{number:02d}.wav")) as wav:
                    pcm = wav.readframes(wav.getnframes())
                finished_at, first_audio_at = None, None
                audio_chunks.clear()
                pending.extend(pcm)
                row = {"number": number, "profile": args.profile, "session": session_id,
                       "question": case["question"], "expect": case["expect"],
                       "input_source": "synthetic_" +
                       manifest.get(str(number), {}).get("voice", "voice_unspecified")}
                try:
                    async with asyncio.timeout(90):
                        while True:
                            event = await events.get()
                            if event["type"] == "user":
                                row["stt"] = event["text"]
                            elif event["type"] == "latency":
                                row["pipeline_latency_s"] = event["seconds"]
                            elif event["type"] == "assistant" and event.get("text", "").strip():
                                row["answer"] = event["text"]
                                row["mode"] = event.get("mode", "llm")
                                row["interrupted"] = event.get("interrupted", False)
                                break
                            elif event["type"] == "error":
                                row["provider_error"] = event["text"]
                            elif event["type"] == "closed":
                                row["error"] = "websocket_closed"
                                break
                    if first_audio_at is not None and finished_at is not None:
                        row["speech_end_to_audio_s"] = round(first_audio_at - finished_at, 4)
                except TimeoutError:
                    row["error"] = "timeout_90s"
                row["audio_bytes"] = sum(map(len, audio_chunks))
                print(json.dumps(row, ensure_ascii=False), flush=True)
                results.append(row)
                output = root / "logs" / f"benchmark-{args.profile}-{session_id}.json"
                output.write_text(json.dumps(results, ensure_ascii=False, indent=2),
                                  encoding="utf-8")
                if "error" in row:
                    break
                await asyncio.sleep(1)
        finally:
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="ws://localhost:7860")
    parser.add_argument("--profile", default="balanced")
    parser.add_argument("--numbers", nargs="+", type=int, default=list(range(1, 26)))
    asyncio.run(run(parser.parse_args()))
