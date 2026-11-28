"""Step 2: speak every utterance in every configured voice with ElevenLabs TTS.

    export ELEVENLABS_API_KEY=...
    python -m src.generate_audio [--limit 20]

Writes out/audio/clean/<clip_id>__<voice>.wav (16 kHz mono). Skips files that
already exist, so it is safe to re-run after a failure.
"""
from __future__ import annotations

import argparse
import os

import numpy as np
import soundfile as sf

from .common import DATA, OUT, load_config, read_csv


# API credits per character (elevenlabs.io/pricing FAQ, 2026-11-28).
CREDITS_PER_CHAR = {"eleven_flash_v2_5": 0.5, "eleven_flash_v2": 0.5, "eleven_v3_conversational": 0.5}


def main(limit: int | None, voice_labels: list[str] | None, dry_run: bool,
         template: int | None = None) -> None:
    cfg = load_config()["tts"]
    voices = [v for v in cfg["voices"] if v["voice_id"] != "REPLACE_ME"]
    if voice_labels:
        voices = [v for v in voices if v["label"] in voice_labels]
    if not voices:
        raise SystemExit("No matching voices with real voice_ids in config.yaml.")

    rows = read_csv(DATA / "scripts.csv")
    if template is not None:  # clip_id ends _<template>: one wording per drug/dose direction
        rows = [r for r in rows if r["clip_id"].rsplit("_", 1)[1] == str(template)]
    rows = rows[:limit]
    outdir = OUT / "audio" / "clean"
    todo = [(r, v) for r in rows for v in voices
            if not (outdir / f"{r['clip_id']}__{v['label']}.wav").exists()]
    chars = sum(len(r["text"]) for r, _ in todo)
    rate = CREDITS_PER_CHAR.get(cfg["model_id"], 1.0)
    print(f"{len(todo)} clips to generate, {chars} chars, ~{chars * rate:.0f} credits ({cfg['model_id']})")
    if dry_run:
        return

    from elevenlabs.client import ElevenLabs  # imported here so tests don't need the SDK
    client = ElevenLabs(api_key=os.environ["ELEVENLABS_API_KEY"])
    outdir.mkdir(parents=True, exist_ok=True)

    sr = int(cfg["output_format"].split("_")[1])
    for r, v in todo:
        path = outdir / f"{r['clip_id']}__{v['label']}.wav"
        chunks = client.text_to_speech.convert(
            voice_id=v["voice_id"],
            text=r["text"],
            model_id=cfg["model_id"],
            output_format=cfg["output_format"],
        )
        pcm = b"".join(chunks)
        audio = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768
        sf.write(path, audio, sr)
        print("ok", path.name)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None, help="only the first N utterances (smoke test)")
    ap.add_argument("--voices", default=None, help="comma-separated voice labels from config.yaml")
    ap.add_argument("--dry-run", action="store_true", help="print the credit estimate, call nothing")
    ap.add_argument("--template", type=int, default=None,
                    help="only scripts with this template index (0, 1, 2): one wording per direction")
    a = ap.parse_args()
    main(a.limit, a.voices.split(",") if a.voices else None, a.dry_run, a.template)
