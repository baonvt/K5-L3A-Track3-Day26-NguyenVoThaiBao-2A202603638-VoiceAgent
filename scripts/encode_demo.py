"""Mux actual timestamped browser screenshots with the app's recorded audio.

Screenshots are held until the next real capture; no transcript or audio is fabricated.
Inputs and output are local ignored artifacts, never part of the Git submission.
"""

from __future__ import annotations

import argparse
import json
import math
from fractions import Fraction
from pathlib import Path

import av
import numpy as np
from PIL import Image


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", default="logs/demo-frames")
    parser.add_argument("--audio", default="logs/demo-audio-source.webm")
    parser.add_argument("--output", default="logs/day26-voice-agent-demo.mp4")
    parser.add_argument("--peak", type=float, default=.75,
                        help="Audio peak ceiling before AAC, leaving headroom for codec overshoot")
    args = parser.parse_args()
    directory = Path(args.frames)
    records = sorted(json.loads((directory / "manifest.json").read_text()), key=lambda x: x["ms"])
    with av.open(args.audio) as source:
        duration = source.duration / av.time_base
    first = Image.open(directory / records[0]["file"]).convert("RGB")
    fps = 10
    with av.open(args.output, "w") as output:
        video = output.add_stream("libx264", rate=fps)
        width, height = first.width // 2 * 2, first.height // 2 * 2
        video.codec_context.width, video.codec_context.height = width, height
        video.codec_context.pix_fmt = "yuv420p"
        video.codec_context.options = {"preset": "veryfast", "crf": "23"}
        sound = output.add_stream("aac", rate=48000)
        sound.codec_context.layout = "stereo"
        index, cached, image = 0, -1, first
        for n in range(math.ceil(duration * fps)):
            stamp = records[0]["ms"] + n * 1000 / fps
            while index + 1 < len(records) and records[index + 1]["ms"] <= stamp:
                index += 1
            if cached != index:
                image = Image.open(directory / records[index]["file"]).convert("RGB")
                cached = index
            frame = av.VideoFrame.from_image(image).reformat(width, height, "yuv420p")
            frame.pts, frame.time_base = n, Fraction(1, fps)
            for packet in video.encode(frame):
                output.mux(packet)
        for packet in video.encode():
            output.mux(packet)
        resampler = av.AudioResampler(format="fltp", layout="stereo", rate=48000)
        # MediaRecorder omits silent packets. Preserve their timestamp gaps rather
        # than concatenating voiced segments and shifting later dialogue early.
        samples = math.ceil(duration * 48000)
        timeline = np.zeros((2, samples), dtype=np.float32)
        with av.open(args.audio) as source:
            for original in source.decode(audio=0):
                for frame in resampler.resample(original):
                    start = round(frame.time * 48000)
                    end = min(samples, start + frame.samples)
                    timeline[:, start:end] = frame.to_ndarray()[:, :end - start]
        for frame in resampler.resample(None):
            start = round(frame.time * 48000)
            end = min(samples, start + frame.samples)
            timeline[:, start:end] = frame.to_ndarray()[:, :end - start]
        original_peak = float(np.max(np.abs(timeline)))
        gain = min(2.0, args.peak / original_peak) if original_peak else 1.0
        timeline *= gain
        for start in range(0, samples, 1024):
            frame = av.AudioFrame.from_ndarray(timeline[:, start:start + 1024].copy(),
                                               format="fltp", layout="stereo")
            frame.sample_rate = 48000
            frame.pts, frame.time_base = start, Fraction(1, 48000)
            for packet in sound.encode(frame):
                output.mux(packet)
        for packet in sound.encode():
            output.mux(packet)
    print(json.dumps({"output": args.output, "duration_s": duration,
                      "real_screenshots": len(records), "audio_samples": samples,
                      "input_audio_peak": original_peak, "applied_gain": gain}))


if __name__ == "__main__":
    main()
