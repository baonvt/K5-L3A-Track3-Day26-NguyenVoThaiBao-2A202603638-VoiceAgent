"""Derive submission metrics from explicitly selected real benchmark files."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

from voice_agent.config import PROJECT_ROOT
from voice_agent.knowledge import KnowledgeBase
from voice_agent.prompts import NOT_FOUND_REPLY


def compact(text):
    return " ".join(text.split())


def summarize(path, kb):
    raw = Path(path).read_bytes()
    rows = json.loads(raw)
    sources = {compact(e.answer.split("\nNguồn:", 1)[0]): e.question for e in kb.entries}
    detail, values = [], []
    for row in rows:
        answer = compact(row.get("answer", ""))
        heading = sources.get(answer)
        refused = answer == compact(NOT_FOUND_REPLY["vi"])
        correct = refused if row["expect"] is None else heading == row["expect"]
        latency = row.get("speech_end_to_audio_s")
        if latency is not None and math.isfinite(latency) and latency >= 0:
            values.append(latency)
        detail.append({"number": row["number"], "correct": correct,
                       "in_scope": row["expect"] is not None, "source_heading": heading,
                       "source_only": heading is not None or refused,
                       "mode": row.get("mode", "llm"),
                       "speech_end_to_audio_s": latency,
                       "pipeline_latency_s": row.get("pipeline_latency_s"),
                       "interrupted": row.get("interrupted", False)})
    values.sort()
    return {"file": Path(path).name, "sha256": hashlib.sha256(raw).hexdigest(),
            "session": rows[0]["session"] if rows else None,
            "profile": rows[0]["profile"] if rows else None,
            "count": len(rows), "correct": sum(x["correct"] for x in detail),
            "source_only": sum(x["source_only"] for x in detail),
            "mode_counts": dict(Counter(x["mode"] for x in detail)),
            "mean_s": round(sum(values) / len(values), 4) if values else None,
            "p90_s": values[math.ceil(len(values) * .9) - 1] if values else None,
            "interrupted": sum(x["interrupted"] for x in detail), "questions": detail}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--evaluation", required=True)
    parser.add_argument("--tuning", nargs="+", required=True)
    parser.add_argument("--output", default="report/metrics.json")
    args = parser.parse_args()
    kb = KnowledgeBase.from_file(PROJECT_ROOT / "knowledge/faq.md")
    evaluation = summarize(args.evaluation, kb)
    if sorted(x["number"] for x in evaluation["questions"]) != list(range(1, 26)):
        raise ValueError("Final evaluation must contain exactly the 25 actual spoken questions")
    tuning = [summarize(path, kb) for path in args.tuning]
    if any(x["count"] < 5 for x in tuning) or len(tuning) < 3:
        raise ValueError("Need at least three measured configurations, each with five questions")
    output = {"method": "synthetic speech through real Pipecat STT/tool/LLM/TTS transport",
              "latency": "end of input WAV to first PCM packet received by client",
              "grading": "exact retrieved source heading or exact refusal; no generated verdicts",
              "evaluation": evaluation, "tuning": tuning}
    Path(args.output).write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n",
                                 encoding="utf-8")
    print(json.dumps({"evaluation": {k: v for k, v in evaluation.items() if k != "questions"},
                      "tuning": [{k: v for k, v in x.items() if k != "questions"} for x in tuning]},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
