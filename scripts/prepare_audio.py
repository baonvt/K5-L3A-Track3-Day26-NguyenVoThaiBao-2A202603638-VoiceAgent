"""Create disclosed synthetic speech fixtures for repeatable voice tests (not committed)."""

from __future__ import annotations

import asyncio
import json
import wave

from voice_agent.config import PROJECT_ROOT
from voice_agent.speech import decode_pcm, synthesize


async def main():
    directory = PROJECT_ROOT / "logs/fixtures"
    directory.mkdir(parents=True, exist_ok=True)
    manifest_path = directory / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    cases = json.loads((PROJECT_ROOT / "eval/questions.json").read_text(encoding="utf-8"))
    for number, case in enumerate(cases, 1):
        target = directory / f"{number:02d}.wav"
        if target.exists():
            continue
        encoded = await synthesize(case["question"], "vi-VN-NamMinhNeural")
        pcm = decode_pcm(encoded, 16000)
        with wave.open(str(target), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(16000)
            wav.writeframes(pcm)
        manifest[str(number)] = {"voice": "vi-VN-NamMinhNeural", "text": case["question"]}
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                                 encoding="utf-8")
        print(f"fixture {number}: {len(pcm) / 32000:.2f}s", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
