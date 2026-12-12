"""Warm neural TTS for known KB answers; no stored replies bypass STT/tool/grounding."""

from __future__ import annotations

import argparse
import asyncio
import time

from voice_agent.config import load_config
from voice_agent.knowledge import KnowledgeBase
from voice_agent.prompts import NOT_FOUND_REPLY
from voice_agent.speech import decode_pcm, synthesize


async def main(numbers):
    cfg = load_config()
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    texts = [cfg.greeting, NOT_FOUND_REPLY[cfg.language]]
    texts.extend(kb.entries[number - 1].answer.split("\nNguồn:", 1)[0] for number in numbers)
    for index, text in enumerate(texts, 1):
        started = time.monotonic()
        encoded = await synthesize(text, cfg.tts_voice, cfg.tts_speed)
        pcm = decode_pcm(encoded)
        print(f"voice {index}/{len(texts)}: {len(pcm) / 48000:.2f}s, "
              f"prepared in {time.monotonic() - started:.2f}s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--entries", nargs="+", type=int, default=[9, 12])
    asyncio.run(main(parser.parse_args().entries))
