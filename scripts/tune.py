"""Run the same five spoken questions, in the same order, for three configurations."""

from __future__ import annotations

import argparse
import asyncio

from voice_benchmark import run


async def main():
    for profile in ("baseline", "balanced", "patient", "bounded"):
        print(f"TUNING {profile}", flush=True)
        await run(argparse.Namespace(url="ws://localhost:7860", profile=profile,
                                     numbers=[1, 9, 10, 18, 21]))


if __name__ == "__main__":
    asyncio.run(main())
